import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import math

class ZoomCanvas(tk.Canvas):
    def __init__(self, parent, on_points_change=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_points_change = on_points_change
        
        # Estado da Imagem
        self.original_image = None
        self.tk_image = None
        self.image_id = None
        self.image_path = None
        
        # Estado de Zoom/Pan
        self.scale = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0
        
        # Pontos (A e B)
        # Lista de dicts: {'id': canvas_id, 'text_id': text_id, 'x': img_x, 'y': img_y, 'label': 'A'}
        self.points = [] 
        self.line_id = None
        self.distance_text_id = None
        
        # Configuração de eventos
        self.bind("<ButtonPress-1>", self.on_click)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<ButtonRelease-1>", self.on_left_release)
        self.bind("<ButtonPress-3>", self.start_pan)
        self.bind("<B3-Motion>", self.pan_move)
        self.bind("<MouseWheel>", self.on_zoom)  # Windows
        self.bind("<Button-4>", self.on_zoom)    # Linux scroll up
        self.bind("<Button-5>", self.on_zoom)    # Linux scroll down
        
        self.pan_start_x = 0
        self.pan_start_y = 0
        
        # Modo de interação: 'mark' para marcar pontos, 'pan' para mover a imagem
        self.mode = "mark"

    def load_image(self, path):
        try:
            self.image_path = path
            self.original_image = Image.open(path)
            
            # Reset view
            self.scale = 1.0
            self.offset_x = 0.0
            self.offset_y = 0.0
            self.points = []
            self.delete("all")
            
            # Fit to canvas initially
            cw = self.winfo_width()
            ch = self.winfo_height()
            iw, ih = self.original_image.size
            if cw > 1 and ch > 1:
                scale_w = cw / iw
                scale_h = ch / ih
                self.scale = min(scale_w, scale_h) * 0.9
                
                # Center
                nw = iw * self.scale
                nh = ih * self.scale
                self.offset_x = (cw - nw) / 2
                self.offset_y = (ch - nh) / 2
            
            self.redraw()
            if self.on_points_change:
                self.on_points_change()
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar imagem: {str(e)}")

    def redraw(self):
        if not self.original_image:
            return
            
        self.delete("all")
        
        # 1. Desenhar Imagem
        # Otimização: Redimensionar a imagem PIL apenas para o tamanho necessário antes de converter para Tk
        # Mas para simplicidade e qualidade, vamos usar resize básico.
        iw, ih = self.original_image.size
        new_w = int(iw * self.scale)
        new_h = int(ih * self.scale)
        
        if new_w <= 0 or new_h <= 0:
            return

        # Resampling bilinear para rapidez e qualidade aceitável
        resized = self.original_image.resize((new_w, new_h), Image.Resampling.BILINEAR)
        self.tk_image = ImageTk.PhotoImage(resized)
        
        # Posicionar no offset
        self.create_image(self.offset_x, self.offset_y, anchor="nw", image=self.tk_image)
        
        # 2. Desenhar Pontos e Linhas
        self.draw_overlays()

    def draw_overlays(self):
        # Desenhar linha se tiver 2 pontos
        if len(self.points) == 2:
            p1 = self.to_canvas_coords(self.points[0]['x'], self.points[0]['y'])
            p2 = self.to_canvas_coords(self.points[1]['x'], self.points[1]['y'])
            self.create_line(p1[0], p1[1], p2[0], p2[1], fill="yellow", width=2, tags="overlay")
            
            # Texto da distância
            mx = (p1[0] + p2[0]) / 2
            my = (p1[1] + p2[1]) / 2
            dist_px = self.calculate_pixel_distance()
            self.create_text(mx, my, text=f"{dist_px:.2f} px", fill="yellow", font=("Arial", 10, "bold"), tags="overlay")

        # Desenhar pontos
        for p in self.points:
            cx, cy = self.to_canvas_coords(p['x'], p['y'])
            r = 5
            self.create_oval(cx-r, cy-r, cx+r, cy+r, fill="red", outline="white", width=2, tags="overlay")
            self.create_text(cx, cy-15, text=p['label'], fill="red", font=("Arial", 12, "bold"), tags="overlay")

    def to_canvas_coords(self, img_x, img_y):
        return (img_x * self.scale + self.offset_x, img_y * self.scale + self.offset_y)

    def to_image_coords(self, cv_x, cv_y):
        return ((cv_x - self.offset_x) / self.scale, (cv_y - self.offset_y) / self.scale)

    def on_click(self, event):
        # Verifica se a tecla Ctrl está pressionada (estado 0x4)
        if event.state & 0x4:
            self.mode = "pan"
            self.start_pan(event)
            return

        # Comportamento padrão: marcar pontos
        self.mode = "mark"
        if not self.original_image or len(self.points) >= 2:
            return
            
        img_x, img_y = self.to_image_coords(event.x, event.y)
        
        # Validar bounds
        w, h = self.original_image.size
        if 0 <= img_x <= w and 0 <= img_y <= h:
            label = "A" if len(self.points) == 0 else "B"
            self.points.append({'x': img_x, 'y': img_y, 'label': label})
            self.redraw()
            if self.on_points_change:
                self.on_points_change()

    def undo_point(self):
        if self.points:
            self.points.pop()
            self.redraw()
            if self.on_points_change:
                self.on_points_change()

    def clear_points(self):
        self.points = []
        self.redraw()
        if self.on_points_change:
            self.on_points_change()

    def calculate_pixel_distance(self):
        if len(self.points) < 2:
            return 0.0
        p1 = self.points[0]
        p2 = self.points[1]
        return math.sqrt((p2['x'] - p1['x'])**2 + (p2['y'] - p1['y'])**2)

    # --- Zoom e Pan ---
    
    def start_pan(self, event):
        self.pan_start_x = event.x
        self.pan_start_y = event.y

    def pan_move(self, event):
        dx = event.x - self.pan_start_x
        dy = event.y - self.pan_start_y
        self.offset_x += dx
        self.offset_y += dy
        self.pan_start_x = event.x
        self.pan_start_y = event.y
        self.redraw()

    def on_drag(self, event):
        if self.mode == "pan":
            self.pan_move(event)

    def on_left_release(self, event):
        self.mode = "mark"

    def on_zoom(self, event):
        if not self.original_image:
            return

        # Fator de zoom
        scale_factor = 1.0
        if event.num == 5 or event.delta < 0:
            scale_factor = 0.9
        elif event.num == 4 or event.delta > 0:
            scale_factor = 1.1

        # Zoom centrado no mouse
        # x_mouse = x_img * old_scale + old_offset
        # x_mouse = x_img * new_scale + new_offset
        # => new_offset = x_mouse - x_img * new_scale
        # => new_offset = x_mouse - ((x_mouse - old_offset)/old_scale) * new_scale
        
        mouse_x = event.x
        mouse_y = event.y
        
        # Posição na imagem antes do zoom
        img_x = (mouse_x - self.offset_x) / self.scale
        img_y = (mouse_y - self.offset_y) / self.scale
        
        new_scale = self.scale * scale_factor
        
        # Limitar zoom
        if new_scale < 0.1 or new_scale > 50:
            return
            
        self.scale = new_scale
        self.offset_x = mouse_x - img_x * self.scale
        self.offset_y = mouse_y - img_y * self.scale
        
        self.redraw()
