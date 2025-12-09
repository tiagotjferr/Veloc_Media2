# Análise de Velocidade Veicular - Monte Carlo

Este aplicativo permite calcular a velocidade média de um veículo a partir de imagens, estimando a incerteza utilizando simulação de Monte Carlo.

## Funcionalidades

- **Interface Gráfica**: Zoom, Pan e marcação de pontos na imagem.
- **Cálculo de Distância**: Calibração pixel/metro baseada em pontos de referência.
- **Simulação de Monte Carlo**:
  - Distribuição Uniforme para distâncias e tempos.
  - Cálculo de Média, Mediana, Desvio Padrão e Intervalo de Confiança (85%).
- **Relatórios**:
  - Exportação de Gráfico (PNG).
  - Relatórios em PDF e DOCX com tabelas e imagens.
  - Salvamento de pontos em CSV.

## Instalação

1. Requer Python 3.10+
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Uso

1. Execute o aplicativo:
   ```bash
   python main.py
   ```
2. Carregue uma imagem.
3. Marque dois pontos (A e B) clicando na imagem.
   - Use o botão direito ou scroll do mouse para Zoom/Pan.
4. Configure os parâmetros (Distâncias e Tempos) no painel direito.
5. Clique em "PROCESSAR SIMULAÇÃO".
6. Visualize os resultados e exporte os relatórios.

## Interpretação dos Resultados

- **IC 85% (Intervalo de Confiança)**: Representa o intervalo central onde se encontram 85% das velocidades simuladas. Calculado entre os percentis 7.5% e 92.5%.
- **Mediana**: O valor central da distribuição (percentil 50%).

## Estrutura do Projeto

- `core/`: Lógica de simulação e utilitários de arquivo.
- `gui/`: Interface gráfica (Tkinter).
- `reports/`: Geração de relatórios PDF e DOCX.
