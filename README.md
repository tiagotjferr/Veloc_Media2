# Cálculo de Velocidade Média por Monte Carlo

## 🎯 Descrição

Este projeto é uma aplicação de desktop desenvolvida em Python com Tkinter que calcula a velocidade média de um veículo a partir da distância e do tempo, utilizando a simulação de Monte Carlo para analisar a distribuição de velocidades e gerar relatórios detalhados.

A ferramenta foi idealizada por **Tiago José Ferreira** como uma solução prática para análises de tráfego e perícia, permitindo a visualização de dados em histogramas e a exportação de relatórios em formatos PDF e DOCX.

## ✨ Funcionalidades

- **Cálculo de Velocidade Média**: Insira a distância (em metros) e o tempo (em segundos) para obter a velocidade média em km/h e m/s.
- **Simulação de Monte Carlo**: Execute simulações para analisar a distribuição de velocidades a partir dos dados de entrada.
- **Visualização de Dados**: Gere um histograma para visualizar a distribuição das velocidades simuladas.
- **Exportação de Relatórios**: Exporte os resultados da simulação, incluindo o histograma, para arquivos PDF e DOCX.
- **Interface Gráfica Intuitiva**: Uma interface simples e direta construída com Tkinter.

## 🛠️ Tecnologias Utilizadas

- **Python 3**: Linguagem de programação principal.
- **Tkinter**: Para a construção da interface gráfica (GUI).
- **Matplotlib**: Para a geração dos gráficos (histograma).
- **NumPy**: Para cálculos numéricos e a simulação de Monte Carlo.
- **ReportLab**: Para a criação de relatórios em PDF.
- **python-docx**: Para a criação de relatórios em DOCX.
- **PyInstaller**: Para a criação do executável da aplicação.

## ⚙️ Instalação e Execução

1.  **Clone o repositório:**
    ```bash
    git clone https://github.com/tiagotjferr/Veloc_Media2.git
    cd Veloc_Media2
    ```

2.  **Crie e ative um ambiente virtual (recomendado):**
    ```bash
    python -m venv venv
    # No Windows
    .\venv\Scripts\activate
    # No macOS/Linux
    source venv/bin/activate
    ```

3.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Execute a aplicação:**
    ```bash
    python -m vehicle_speed_mc.main
    ```

## 🚀 Como Usar

1.  Abra a aplicação.
2.  Insira a distância percorrida (em metros) e o tempo gasto (em segundos) nos campos correspondentes.
3.  Clique em **"Calcular"** para ver a velocidade média.
4.  Para gerar relatórios, clique em **"Exportar para PDF"** ou **"Exportar para DOCX"**.
5.  O menu **"Ajuda > Sobre..."** exibe informações sobre o projeto.

## 📂 Estrutura do Projeto

```
.
├── vehicle_speed_mc/
│   ├── core/
│   │   ├── __init__.py
│   │   └── monte_carlo.py
│   ├── gui/
│   │   ├── __init__.py
│   │   └── app.py
│   ├── reports/
│   │   ├── __init__.py
│   │   ├── docx_report.py
│   │   └── pdf_report.py
│   ├── __init__.py
│   └── main.py
├── requirements.txt
└── README.md
```

## 🤝 Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir uma *issue* ou enviar um *pull request*.

## 📄 Licença

Este projeto é distribuído sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.
