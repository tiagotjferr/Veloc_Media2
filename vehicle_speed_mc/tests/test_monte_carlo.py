import pytest
import numpy as np
from vehicle_speed_mc.core.monte_carlo import simular_monte_carlo, calcular_estatisticas

def test_calculo_estatisticas():
    dados = np.array([10, 20, 30, 40, 50])
    stats = calcular_estatisticas(dados)
    
    assert stats['media'] == 30.0
    assert stats['mediana'] == 30.0
    assert stats['std'] == pytest.approx(15.811, 0.001)

def test_simulacao_monte_carlo_basica():
    # Caso determinístico (distancias iguais, tempos iguais)
    res = simular_monte_carlo(100, 100, 10, 10, n_simulacoes=100)
    
    vels = res['amostras']['velocidades_ms']
    assert np.allclose(vels, 10.0)
    assert res['estatisticas']['media'] == 36.0 # 10 m/s * 3.6 = 36 km/h

def test_simulacao_monte_carlo_variacao():
    # 100m +/- 0, 10s +/- 0 (mas vamos variar um pouco para teste)
    res = simular_monte_carlo(90, 110, 9, 11, n_simulacoes=1000)
    
    assert len(res['amostras']['distancias']) == 1000
    assert 90 <= res['amostras']['distancias'].min()
    assert res['amostras']['distancias'].max() <= 110
