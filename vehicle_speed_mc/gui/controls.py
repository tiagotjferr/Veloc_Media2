import tkinter as tk
from tkinter import ttk, messagebox

class ParameterFrame(ttk.LabelFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, text="Parâmetros", **kwargs)
        
        # Variáveis de Controle
        self.var_dist_medida = tk.DoubleVar(value=10.0)
        self.var_dist_anterior = tk.DoubleVar(value=9.8)
        self.var_dist_posterior = tk.DoubleVar(value=10.2)
        
        self.var_tempo_inicial = tk.DoubleVar(value=0.0)
        self.var_tempo_final = tk.DoubleVar(value=2.0)
        
        # Novo: Tempo calculado e desvio
        self.var_tempo_calculado = tk.DoubleVar() # Será calculado a partir de inicial/final
        self.var_qtde_frames = tk.IntVar(value=0)
        self.var_desvio_tempo = tk.DoubleVar()

        self.var_usar_dist_tempo = tk.BooleanVar(value=False)
        self.var_n_simulacoes = tk.IntVar(value=10000)
        
        self._init_ui()
        self._add_traces()
        self._update_tempo_calculado() # Call once for initial state

    def _init_ui(self):
        row = 0
        
        # --- Distância ---
        ttk.Label(self, text="Distância Medida (m):").grid(row=row, column=0, sticky="e", padx=5, pady=2)
        ttk.Entry(self, textvariable=self.var_dist_medida).grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1
        
        ttk.Label(self, text="Distância Anterior (m):").grid(row=row, column=0, sticky="e", padx=5, pady=2)
        ttk.Entry(self, textvariable=self.var_dist_anterior).grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1
        
        ttk.Label(self, text="Distância Posterior (m):").grid(row=row, column=0, sticky="e", padx=5, pady=2)
        ttk.Entry(self, textvariable=self.var_dist_posterior).grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1
        
        ttk.Separator(self, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=5)
        row += 1
        
        # --- Tempo ---
        ttk.Label(self, text="Tempo Inicial (s):").grid(row=row, column=0, sticky="e", padx=5, pady=2)
        ttk.Entry(self, textvariable=self.var_tempo_inicial).grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1
        
        ttk.Label(self, text="Tempo Final (s):").grid(row=row, column=0, sticky="e", padx=5, pady=2)
        ttk.Entry(self, textvariable=self.var_tempo_final).grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1

        # --- Variação de Tempo (agora é o tempo calculado) ---
        self.lbl_tempo_calc = ttk.Label(self, text="Variação de Tempo (s):")
        self.lbl_tempo_calc.grid(row=row, column=0, sticky="e", padx=5, pady=2)
        self.entry_tempo_calc = ttk.Entry(self, textvariable=self.var_tempo_calculado, state="readonly")
        self.entry_tempo_calc.grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1

        # --- Checkbox para usar a variação ---
        chk = ttk.Checkbutton(self, text="Utilizar variação de distribuição Normal de tempo?", 
                              variable=self.var_usar_dist_tempo, command=self._toggle_time_var)
        chk.grid(row=row, column=0, columnspan=2, sticky="w", padx=5, pady=5)
        row += 1

        # --- Novos campos dinâmicos ---
        self.lbl_frames = ttk.Label(self, text="Quantidade de frames (fps):")
        self.lbl_frames.grid(row=row, column=0, sticky="e", padx=5, pady=2)
        self.entry_frames = ttk.Entry(self, textvariable=self.var_qtde_frames)
        self.entry_frames.grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1

        self.lbl_desvio = ttk.Label(self, text="Desvio de tempo (s):")
        self.lbl_desvio.grid(row=row, column=0, sticky="e", padx=5, pady=2)
        self.entry_desvio = ttk.Entry(self, textvariable=self.var_desvio_tempo)
        self.entry_desvio.grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1

        ttk.Separator(self, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=5)
        row += 1

        # --- Simulação ---
        ttk.Label(self, text="Nº Simulações:").grid(row=row, column=0, sticky="e", padx=5, pady=2)
        ttk.Entry(self, textvariable=self.var_n_simulacoes).grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        row += 1
        
        self.columnconfigure(1, weight=1)
        self._toggle_time_var() # Estado inicial

    def _add_traces(self):
        """Adiciona observadores para atualizar campos calculados."""
        self.var_tempo_inicial.trace_add("write", self._update_tempo_calculado)
        self.var_tempo_final.trace_add("write", self._update_tempo_calculado)
        self.var_qtde_frames.trace_add("write", self._update_desvio_from_frames)

    def _update_tempo_calculado(self, *args):
        """Calcula e atualiza o campo 'Variação de Tempo'."""
        try:
            tf = self.var_tempo_final.get()
            ti = self.var_tempo_inicial.get()
            dt = tf - ti
            self.var_tempo_calculado.set(round(dt, 4))
        except tk.TclError:
            self.var_tempo_calculado.set(0)

    def _update_desvio_from_frames(self, *args):
        """Calcula o desvio de tempo com base nos frames por segundo."""
        try:
            frames = self.var_qtde_frames.get()
            if frames > 0:
                desvio = 1 / frames
                self.var_desvio_tempo.set(round(desvio, 4))
                self.entry_desvio.config(state="readonly")
            else:
                self.entry_desvio.config(state="normal")
        except (tk.TclError, ZeroDivisionError):
            self.var_desvio_tempo.set(0)
            self.entry_desvio.config(state="normal")

    def _toggle_time_var(self):
        """Mostra ou esconde os campos de variação de tempo."""
        use_variation = self.var_usar_dist_tempo.get()
        
        if use_variation:
            self.lbl_frames.grid()
            self.entry_frames.grid()
            self.lbl_desvio.grid()
            self.entry_desvio.grid()
            self._update_desvio_from_frames() # Atualiza o estado do campo de desvio
        else:
            self.lbl_frames.grid_remove()
            self.entry_frames.grid_remove()
            self.lbl_desvio.grid_remove()
            self.entry_desvio.grid_remove()

    def get_parameters(self):
        """Retorna dict com parâmetros validados ou lança ValueError."""
        try:
            d_med = self.var_dist_medida.get()
            d_ant = self.var_dist_anterior.get()
            d_pos = self.var_dist_posterior.get()
            
            dt_nominal = self.var_tempo_calculado.get()
            n_sim = self.var_n_simulacoes.get()
            
            if d_pos < d_ant:
                raise ValueError("Distância Posterior deve ser maior ou igual à Anterior.")

            params = {
                'd_min': d_ant,
                'd_max': d_pos,
                'n_sim': n_sim,
                'd_medida': d_med,
                'dt_nominal': dt_nominal,
                'usar_dist_tempo': self.var_usar_dist_tempo.get()
            }

            if params['usar_dist_tempo']:
                desvio = self.var_desvio_tempo.get()
                if desvio <= 0:
                    raise ValueError("O desvio de tempo deve ser um valor positivo.")
                params['t_min'] = dt_nominal - desvio
                params['t_max'] = dt_nominal + desvio
                params['desvio_tempo'] = desvio
            else:
                params['t_min'] = dt_nominal
                params['t_max'] = dt_nominal
                params['desvio_tempo'] = 0

            return params
            
        except tk.TclError as e:
            raise ValueError(f"Verifique os campos numéricos. Erro: {e}")
