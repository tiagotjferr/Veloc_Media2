import numpy as np
from typing import Dict, Any

def calcular_estatisticas(dados: np.ndarray) -> Dict[str, float]:
    """
    Calcula estatísticas descritivas para um array de dados.
    """
    if len(dados) == 0:
        return {
            "media": 0.0, "std": 0.0, "mediana": 0.0,
            "ic85_inf": 0.0, "ic85_sup": 0.0
        }

    media = float(np.mean(dados))
    std = float(np.std(dados, ddof=1))
    mediana = float(np.percentile(dados, 50))
    ic85_inf = float(np.percentile(dados, 7.5))
    ic85_sup = float(np.percentile(dados, 92.5))
    
    return {
        "media": media,
        "std": std,
        "mediana": mediana,
        "ic85_inf": ic85_inf,
        "ic85_sup": ic85_sup
    }

def simular_monte_carlo(
    dist_min: float,
    dist_max: float,
    tempo_min: float,
    tempo_max: float,
    n_simulacoes: int = 10000
) -> Dict[str, Any]:
    """
    Executa a simulação de Monte Carlo para calcular a velocidade.
    """
    if n_simulacoes < 100:
        pass  # Permite, mas idealmente a UI avisa
    
    if tempo_min <= 0 or tempo_max <= 0:
        raise ValueError("Os intervalos de tempo devem ser positivos.")

    # 1. Gerar Amostras
    if tempo_min == tempo_max: # Cenário de tempo fixo
        # Usar distribuição Normal para a distância para obter um gráfico gaussiano
        media_dist = (dist_min + dist_max) / 2
        # Assumir que o intervalo [min, max] contém ~99.7% da distribuição (6 sigma)
        sigma_dist = (dist_max - media_dist) / 3 
        Distancias_Possiveis = np.random.normal(media_dist, sigma_dist, n_simulacoes)
        Tempos_Possiveis = np.full(n_simulacoes, tempo_min)
    else: # Cenário com variação de tempo
                # Usar distribuição Normal para ambos para garantir um gráfico gaussiano
                media_dist = (dist_min + dist_max) / 2
                sigma_dist = (dist_max - media_dist) / 3
                Distancias_Possiveis = np.random.normal(media_dist, sigma_dist, n_simulacoes)
                
                media_tempo = (tempo_min + tempo_max) / 2
                sigma_tempo = (tempo_max - media_tempo) / 3
                Tempos_Possiveis = np.random.normal(media_tempo, sigma_tempo, n_simulacoes)
        
    # 2. Calcular Velocidades
    mask = Tempos_Possiveis > 1e-9
    Distancias_Possiveis = Distancias_Possiveis[mask]
    Tempos_Possiveis = Tempos_Possiveis[mask]
        
    velocidades_ms = Distancias_Possiveis / Tempos_Possiveis
    velocidades_kmh = velocidades_ms * 3.6
    
    # 3. Calcular Estatísticas para ambas as unidades
    stats_ms = calcular_estatisticas(velocidades_ms)
    stats_kmh = calcular_estatisticas(velocidades_kmh)
    
    return {
        "amostras": {
            "distancias": Distancias_Possiveis,
            "tempos": Tempos_Possiveis,
            "velocidades_ms": velocidades_ms,
            "velocidades_kmh": velocidades_kmh
        },
        "estatisticas_ms": stats_ms,
        "estatisticas_kmh": stats_kmh
    }
