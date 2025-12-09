import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import os
import threading
from datetime import datetime

from vehicle_speed_mc.gui.image_canvas import ZoomCanvas
from vehicle_speed_mc.gui.controls import ParameterFrame
from vehicle_speed_mc.core.monte_carlo import simular_monte_carlo
from vehicle_speed_mc.core.io_utils import salvar_pontos_csv, carregar_pontos_csv, gerar_imagem_anotada, salvar_dados_simulacao_csv

class VehicleSpeedApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cálculo de Velocidade Média - Monte Carlo")
        self.geometry("1200x800")
        
        # Estado
        self.results_data = None
        self.current_image_path = None
        
        # Layout Principal
        # PanedWindow para dividir Imagem (Esq) e Controles/Resultados (Dir)
        self.paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.paned.pack(fill=tk.BOTH, expand=True)
        
        # Frame Esquerdo (Imagem)
        self.frame_image = ttk.Frame(self.paned)
        self.paned.add(self.frame_image, weight=3)
        
        # Frame Direito (Controles + Resultados)
        self.frame_right = ttk.Frame(self.paned)
        self.paned.add(self.frame_right, weight=1)
        
        self._init_menu()
        self._init_image_frame()
        self._init_right_frame()
        
    def _init_image_frame(self):
        # Toolbar
        toolbar = ttk.Frame(self.frame_image)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Carregar Imagem", command=self.load_image).pack(side=tk.LEFT, padx=2)
        
        self.btn_undo = ttk.Button(toolbar, text="Apagar Ponto", command=self.undo_point, state=tk.DISABLED)
        self.btn_undo.pack(side=tk.LEFT, padx=2)
        
        self.btn_save_pts = ttk.Button(toolbar, text="Salvar Pontos", command=self.save_points, state=tk.DISABLED)
        self.btn_save_pts.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(toolbar, text="Carregar Pontos", command=self.load_points).pack(side=tk.LEFT, padx=2)
        
        # Canvas
        self.canvas = ZoomCanvas(self.frame_image, bg="#333", on_points_change=self.on_points_update)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
    def _init_right_frame(self):
        # Notebook para organizar Controles e Resultados? Ou Scrollable Frame?
        # O requisito diz: Frames Imagem, Parâmetros, Resultados.
        # Vamos usar um Frame Scrollavel para a direita se ficar muito grande, mas por enquanto pack simples.
        
        # --- Parâmetros ---
        self.params_frame = ParameterFrame(self.frame_right)
        self.params_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Botão Processar
        self.btn_process = ttk.Button(self.frame_right, text="PROCESSAR SIMULAÇÃO", command=self.run_simulation, state=tk.DISABLED)
        self.btn_process.pack(fill=tk.X, padx=10, pady=10)
        
        # --- Resultados ---
        self.results_frame = ttk.LabelFrame(self.frame_right, text="Resultados")
        self.results_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Notebook dentro de resultados para Texto e Gráfico
        self.res_tabs = ttk.Notebook(self.results_frame)
        self.res_tabs.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Tab Relatório (Texto)
        self.txt_report = tk.Text(self.res_tabs, height=15, width=40)
        self.res_tabs.add(self.txt_report, text="Relatório")
        
        # Tab Gráfico
        self.frame_graph = ttk.Frame(self.res_tabs)
        self.res_tabs.add(self.frame_graph, text="Gráfico")
        
        # Botões de Exportação
        export_bar = ttk.Frame(self.results_frame)
        export_bar.pack(fill=tk.X, pady=5)
        ttk.Button(export_bar, text="Salvar Gráfico", command=self.export_graph).pack(side=tk.LEFT, padx=2, expand=True)
        ttk.Button(export_bar, text="Gerar PDF", command=self.export_pdf).pack(side=tk.LEFT, padx=2, expand=True)
        ttk.Button(export_bar, text="Gerar Word", command=self.export_docx).pack(side=tk.LEFT, padx=2, expand=True)
        ttk.Button(export_bar, text="Exportar Valores", command=self.export_values).pack(side=tk.LEFT, padx=2, expand=True)

    # --- Actions ---
    
    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Imagens", "*.jpg *.jpeg *.png *.bmp *.tiff")])
        if path:
            self.current_image_path = path
            self.canvas.load_image(path)
            self.btn_save_pts.config(state=tk.DISABLED)
            self.btn_undo.config(state=tk.DISABLED)
            self.results_data = None
            self.txt_report.delete(1.0, tk.END)

    def on_points_update(self):
        # Atualiza estado dos botões
        n = len(self.canvas.points)
        if n > 0:
            self.btn_undo.config(state=tk.NORMAL)
        else:
            self.btn_undo.config(state=tk.DISABLED)
            
        if n == 2:
            self.btn_save_pts.config(state=tk.NORMAL)
            self.btn_process.config(state=tk.NORMAL)
        else:
            self.btn_process.config(state=tk.DISABLED)
            # self.btn_save_pts.config(state=tk.DISABLED) # Pode salvar 1 ponto? Melhor só 2.

    def undo_point(self):
        self.canvas.undo_point()

    def save_points(self):
        if not self.current_image_path or len(self.canvas.points) < 1:
            return
            
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            try:
                dist = self.canvas.calculate_pixel_distance()
                size = self.canvas.original_image.size
                salvar_pontos_csv(path, self.current_image_path, size, dist, self.canvas.points)
                messagebox.showinfo("Sucesso", "Pontos salvos com sucesso.")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar: {e}")

    def load_points(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if path:
            try:
                data = carregar_pontos_csv(path)
                
                # Verificar imagem
                if data['image_path'] != self.current_image_path:
                    # Tentar carregar a imagem do CSV se a atual estiver vazia ou for diferente
                    if not self.current_image_path or messagebox.askyesno("Imagem Diferente", "O arquivo de pontos refere-se a outra imagem. Deseja carregar a imagem original?"):
                        if os.path.exists(data['image_path']):
                            self.load_image_direct(data['image_path'])
                        else:
                            messagebox.showwarning("Aviso", f"Imagem original não encontrada: {data['image_path']}")
                            # Continua carregando pontos na imagem atual?
                            # Melhor abortar ou avisar.
                            if not messagebox.askyesno("Continuar?", "Imagem original não encontrada. Tentar plotar pontos na imagem atual (pode haver desalinhamento)?"):
                                return

                self.canvas.points = data['points']
                self.canvas.redraw()
                self.on_points_update()
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar: {e}")

    def load_image_direct(self, path):
        self.current_image_path = path
        self.canvas.load_image(path)

    def run_simulation(self):
        try:
            params = self.params_frame.get_parameters()
            px_dist = self.canvas.calculate_pixel_distance()
            if px_dist <= 0:
                messagebox.showwarning("Aviso", "Marque dois pontos na imagem.")
                return

            self.config(cursor="watch")
            self.update()

            res = simular_monte_carlo(
                params['d_min'], params['d_max'],
                params['t_min'], params['t_max'],
                params['n_sim']
            )

            res['meta'] = params
            res['meta']['pixel_distance'] = px_dist
            res['meta']['meters_per_pixel'] = params['d_medida'] / px_dist if px_dist > 0 else 0

            self.results_data = res
            self.display_results(res)

        except ValueError as ve:
            messagebox.showerror("Erro de Validação", str(ve))
        except Exception as e:
            messagebox.showerror("Erro Crítico", f"Falha na simulação: {e}")
        finally:
            self.config(cursor="")

    def display_results(self, res):
        stats_kmh = res['estatisticas_kmh']
        stats_ms = res['estatisticas_ms']
        meta = res['meta']
        
        lines = [
            "=== RESULTADOS DA SIMULAÇÃO ===",
            f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            "",
            "--- Parâmetros ---",
            f"Distância Medida (Ref): {meta['d_medida']:.3f} m",
            f"Distância Pixels: {meta['pixel_distance']:.2f} px",
            f"Fator de Escala: {meta['meters_per_pixel']:.4f} m/px",
            f"Intervalo Distância: [{meta['d_min']:.3f}, {meta['d_max']:.3f}] m",
            f"Intervalo Tempo: [{meta['t_min']:.4f}, {meta['t_max']:.4f}] s (Nominal: {meta['dt_nominal']:.4f}s)",
            f"Nº Simulações: {meta['n_sim']}",
            "",
            "--- Estatísticas de Velocidade (km/h) ---",
            f"Média: {stats_kmh['media']:.2f} km/h",
            f"Mediana: {stats_kmh['mediana']:.2f} km/h",
            f"Desvio Padrão: {stats_kmh['std']:.2f} km/h",
            f"IC 85%: [{stats_kmh['ic85_inf']:.2f}, {stats_kmh['ic85_sup']:.2f}] km/h",
            "",
            "--- Estatísticas de Velocidade (m/s) ---",
            f"Média: {stats_ms['media']:.2f} m/s",
            f"Mediana: {stats_ms['mediana']:.2f} m/s",
            f"Desvio Padrão: {stats_ms['std']:.2f} m/s",
            f"IC 85%: [{stats_ms['ic85_inf']:.2f}, {stats_ms['ic85_sup']:.2f}] m/s",
        ]
        
        self.txt_report.delete(1.0, tk.END)
        self.txt_report.insert(tk.END, "\n".join(lines))
        
        self.plot_graph(res)
        self.res_tabs.select(1)

    def plot_graph(self, res, unit='km/h'):
        for widget in self.frame_graph.winfo_children():
            widget.destroy()
            
        fig = plt.Figure(figsize=(5, 3.5), dpi=100)
        ax = fig.add_subplot(111)
        
        if unit == 'km/h':
            vels = res['amostras']['velocidades_kmh']
            stats = res['estatisticas_kmh']
            xlabel = "Velocidade (km/h)"
        else:
            vels = res['amostras']['velocidades_ms']
            stats = res['estatisticas_ms']
            xlabel = "Velocidade (m/s)"

        n_bins = 100
        ax.hist(vels, bins=n_bins, density=True, alpha=0.6, color='skyblue', label='Simulação')
        
        ax.axvline(stats['media'], color='red', linestyle='--', linewidth=1, label=f'Média ({stats["media"]:.1f})')
        ax.axvline(stats['mediana'], color='green', linestyle='-', linewidth=1, label=f'Mediana ({stats["mediana"]:.1f})')
        ax.axvline(stats['ic85_inf'], color='orange', linestyle=':', linewidth=2, label='IC 85%')
        ax.axvline(stats['ic85_sup'], color='orange', linestyle=':', linewidth=2)
        
        xmin, xmax = ax.get_xlim()
        x = np.linspace(xmin, xmax, 100)
        p = (1 / (stats['std'] * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x - stats['media']) / stats['std'])**2)
        ax.plot(x, p, 'k', linewidth=1, label='Normal Fit')
        
        ax.set_title("Distribuição de Velocidades")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Densidade")
        ax.legend(fontsize='small')
        
        canvas_plot = FigureCanvasTkAgg(fig, master=self.frame_graph)
        canvas_plot.draw()
        canvas_plot.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.current_figure = fig

    def export_graph(self):
        if hasattr(self, 'current_figure'):
            path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
            if path:
                self.current_figure.savefig(path, dpi=150)
                messagebox.showinfo("Sucesso", "Gráfico salvo.")

    def export_values(self):
        if not self.results_data:
            messagebox.showwarning("Aviso", "Não há dados de simulação para exportar. Execute a simulação primeiro.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV (Valores da Simulação)", "*.csv")],
            title="Salvar Valores da Simulação"
        )

        if path:
            try:
                self.config(cursor="watch")
                self.update()
                salvar_dados_simulacao_csv(path, self.results_data)
                messagebox.showinfo("Sucesso", f"Dados da simulação exportados para:\n{path}")
            except Exception as e:
                messagebox.showerror("Erro na Exportação", f"Ocorreu um erro ao salvar o arquivo CSV: {e}")
            finally:
                self.config(cursor="")

    def export_pdf(self):
        if not self.results_data:
            messagebox.showwarning("Aviso", "Não há resultados para exportar.")
            return
            
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not path:
            return

        from vehicle_speed_mc.reports.pdf_report import gerar_relatorio_pdf
        graph_img_path = "temp_graph_export.png"
        annotated_img_path = "temp_annotated_export.jpg"
        
        try:
            self.config(cursor="watch")
            self.update()
            
            # 1. Salvar o gráfico atual em um arquivo temporário
            if hasattr(self, 'current_figure'):
                self.current_figure.savefig(graph_img_path, dpi=150)
            else:
                # Se não houver gráfico, não podemos continuar
                messagebox.showerror("Erro", "Gráfico não encontrado para exportação.")
                return

            # 2. Gerar a imagem anotada
            if self.current_image_path and os.path.exists(self.current_image_path):
                gerar_imagem_anotada(self.current_image_path, self.canvas.points, annotated_img_path)
            else:
                annotated_img_path = None # Garante que não vai falhar se não houver imagem

            # 3. Chamar a geração do relatório
            gerar_relatorio_pdf(
                filepath=path,
                results_data=self.results_data,
                original_image_path=self.current_image_path,
                annotated_image_path=annotated_img_path,
                graph_image_path=graph_img_path,
                report_text=self.txt_report.get("1.0", tk.END)
            )
            messagebox.showinfo("Sucesso", f"Relatório PDF gerado com sucesso em:\n{path}")

        except Exception as e:
            messagebox.showerror("Erro ao Gerar PDF", f"Ocorreu um erro inesperado: {e}")
        finally:
            # 4. Limpar arquivos temporários
            if os.path.exists(graph_img_path):
                os.remove(graph_img_path)
            if annotated_img_path and os.path.exists(annotated_img_path):
                os.remove(annotated_img_path)
            self.config(cursor="")

    def export_docx(self):
        if not self.results_data:
            return
        path = filedialog.asksaveasfilename(defaultextension=".docx", filetypes=[("Word", "*.docx")])
        if path:
            from vehicle_speed_mc.reports.docx_report import gerar_relatorio_docx
            graph_img = "temp_graph.docx.png"
            annotated_img = "temp_annotated.docx.jpg"
            
            try:
                self.current_figure.savefig(graph_img, dpi=150)
                
                if self.current_image_path:
                    gerar_imagem_anotada(self.current_image_path, self.canvas.points, annotated_img)
                
                gerar_relatorio_docx(path, self.results_data, self.current_image_path, annotated_img, graph_img, report_text=self.txt_report.get("1.0", tk.END))
                messagebox.showinfo("Sucesso", "DOCX gerado.")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro no DOCX: {e}")
            finally:
                if os.path.exists(graph_img):
                    os.remove(graph_img)
                if os.path.exists(annotated_img):
                    os.remove(annotated_img)

    def _init_menu(self):
        menubar = tk.Menu(self)
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Sobre...", command=self.show_about)
        menubar.add_cascade(label="Ajuda", menu=help_menu)
        self.config(menu=menubar)

    def show_about(self):
        messagebox.showinfo(
            "Sobre o Velocidade Média Calculator",
            "Cálculo de Velocidade Média por Monte Carlo\n\n"
            "Idealizador: Tiago José Ferreira\n"
            "Versão: 1.0"
        )

