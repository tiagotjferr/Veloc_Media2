import csv
import os
from typing import List, Dict, Any
from PIL import Image, ImageDraw, ImageFont

def salvar_pontos_csv(
    filepath: str,
    image_path: str,
    image_size: tuple,
    pixel_distance: float,
    points: List[Dict[str, Any]]
) -> None:
    """
    Salva os pontos marcados em um arquivo CSV.
    """
    header = ['image_path', 'image_width', 'image_height', 'pixel_distance', 'point_label', 'point_x', 'point_y']
    
    with open(filepath, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        
        for p in points:
            writer.writerow([
                image_path,
                image_size[0],
                image_size[1],
                pixel_distance,
                p.get('label'),
                p.get('x'),
                p.get('y')
            ])

def carregar_pontos_csv(filepath: str) -> Dict[str, Any]:
    """
    Carrega pontos de um arquivo CSV.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")
        
    data = {
        'image_path': None,
        'image_size': (0, 0),
        'pixel_distance': 0.0,
        'points': []
    }
    
    with open(filepath, mode='r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if data['image_path'] is None:
                data['image_path'] = row['image_path']
                data['image_size'] = (int(row['image_width']), int(row['image_height']))
                data['pixel_distance'] = float(row['pixel_distance'])
            
            data['points'].append({
                'label': row['point_label'],
                'x': float(row['point_x']),
                'y': float(row['point_y'])
            })
            
    return data

def gerar_imagem_anotada(image_path: str, points: List[Dict[str, Any]], output_path: str):
    """
    Gera uma cópia da imagem com os pontos e linhas desenhados.
    """
    if not image_path or not os.path.exists(image_path):
        return None
        
    try:
        img = Image.open(image_path).convert("RGB")
        draw = ImageDraw.Draw(img)
        
        # Tentar carregar fonte, senão default
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
            
        # Desenhar linha
        if len(points) >= 2:
            p1 = (points[0]['x'], points[0]['y'])
            p2 = (points[1]['x'], points[1]['y'])
            draw.line([p1, p2], fill="yellow", width=5)
            
            # Desenhar texto distância? Opcional.
            
        # Desenhar pontos
        r = 10
        for p in points:
            x, y = p['x'], p['y']
            label = p['label']
            draw.ellipse((x-r, y-r, x+r, y+r), outline="red", width=3)
            draw.text((x+r+5, y-r), label, fill="red", font=font)
            
        img.save(output_path)
        return output_path
    except Exception as e:
        print(f"Erro ao gerar imagem anotada: {e}")
        return None

def salvar_dados_simulacao_csv(filepath: str, dados_simulacao: Dict[str, Any]):
    """
    Salva os resultados detalhados da simulação de Monte Carlo em um arquivo CSV.
    """
    header = ['amostr-n', 'distancia_m', 'tempo_s', 'velocidade_ms', 'velocidade_kmh']
    
    amostras = dados_simulacao.get('amostras', {})
    distancias = amostras.get('distancias', [])
    tempos = amostras.get('tempos', [])
    vel_ms = amostras.get('velocidades_ms', [])
    vel_kmh = amostras.get('velocidades_kmh', [])
    
    num_amostras = len(distancias)
    
    with open(filepath, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        
        for i in range(num_amostras):
            writer.writerow([
                i + 1,
                distancias[i] if i < len(distancias) else 'N/A',
                tempos[i] if i < len(tempos) else 'N/A',
                vel_ms[i] if i < len(vel_ms) else 'N/A',
                vel_kmh[i] if i < len(vel_kmh) else 'N/A',
            ])
