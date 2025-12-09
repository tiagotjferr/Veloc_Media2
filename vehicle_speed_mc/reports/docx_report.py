from docx import Document
from docx.shared import Inches
import os

def gerar_relatorio_docx(filepath, results_data, original_image_path, annotated_image_path, graph_image_path, report_text=""):
    doc = Document()
    doc.add_heading('Relatório de Análise de Velocidade - Monte Carlo', 0)

    # Resumo da Metodologia
    doc.add_heading('Resumo da Metodologia', level=1)
    p = doc.add_paragraph()
    p.add_run('O cálculo da velocidade é fundamentado na equação ')
    p.add_run('Velocidade = Distância / Tempo').italic = True
    p.add_run('. Para estimar a incerteza associada, foi aplicada a Simulação de Monte Carlo. Amostras aleatórias para as variáveis ')
    p.add_run('Distância').italic = True
    p.add_run(' e ')
    p.add_run('Tempo').italic = True
    p.add_run(' foram geradas a partir de uma ')
    p.add_run('distribuição de probabilidade Normal (Gaussiana)').bold = True
    p.add_run(', assumindo que os intervalos de entrada representam aproximadamente 6 desvios padrão (cobertura de 99.7%). A velocidade foi então calculada para cada par de amostras, resultando em uma distribuição de velocidades a partir da qual as estatísticas descritivas e o intervalo de confiança foram derivados.')

    stats_kmh = results_data.get('estatisticas_kmh', {})
    stats_ms = results_data.get('estatisticas_ms', {})
    meta = results_data.get('meta', {})

    # Parâmetros
    doc.add_heading('Parâmetros de Entrada', level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Parâmetro'
    hdr_cells[1].text = 'Valor'

    params_list = [
        ("Distância Medida (Ref)", f"{meta['d_medida']:.3f} m"),
        ("Distância em Pixels", f"{meta['pixel_distance']:.2f} px"),
        ("Intervalo de Distância", f"[{meta['d_min']:.3f}, {meta['d_max']:.3f}] m"),
        ("Intervalo de Tempo", f"[{meta['t_min']:.4f}, {meta['t_max']:.4f}] s"),
        ("Nº Simulações", str(meta['n_sim']))
    ]

    for item, val in params_list:
        row_cells = table.add_row().cells
        row_cells[0].text = item
        row_cells[1].text = val

    # Resultados
    doc.add_heading('Resultados Estatísticos', level=1)

    # Tabela para km/h
    doc.add_paragraph('Velocidade em km/h', style='Heading 2')
    table_kmh = doc.add_table(rows=1, cols=2)
    table_kmh.style = 'Table Grid'
    hdr_kmh = table_kmh.rows[0].cells
    hdr_kmh[0].text = 'Estatística'
    hdr_kmh[1].text = 'Valor (km/h)'

    res_list_kmh = [
        ("Média", f"{stats_kmh.get('media', 0):.2f}"),
        ("Mediana", f"{stats_kmh.get('mediana', 0):.2f}"),
        ("Desvio Padrão", f"{stats_kmh.get('std', 0):.2f}"),
        ("IC 85% Inferior", f"{stats_kmh.get('ic85_inf', 0):.2f}"),
        ("IC 85% Superior", f"{stats_kmh.get('ic85_sup', 0):.2f}")
    ]

    for item, val in res_list_kmh:
        row_cells = table_kmh.add_row().cells
        row_cells[0].text = item
        row_cells[1].text = val

    # Tabela para m/s
    doc.add_paragraph('Velocidade em m/s', style='Heading 2')
    table_ms = doc.add_table(rows=1, cols=2)
    table_ms.style = 'Table Grid'
    hdr_ms = table_ms.rows[0].cells
    hdr_ms[0].text = 'Estatística'
    hdr_ms[1].text = 'Valor (m/s)'

    res_list_ms = [
        ("Média", f"{stats_ms.get('media', 0):.2f}"),
        ("Mediana", f"{stats_ms.get('mediana', 0):.2f}"),
        ("Desvio Padrão", f"{stats_ms.get('std', 0):.2f}"),
        ("IC 85% Inferior", f"{stats_ms.get('ic85_inf', 0):.2f}"),
        ("IC 85% Superior", f"{stats_ms.get('ic85_sup', 0):.2f}")
    ]

    for item, val in res_list_ms:
        row_cells = table_ms.add_row().cells
        row_cells[0].text = item
        row_cells[1].text = val

    doc.add_paragraph(
        "\nO Intervalo de Confiança de 85% (IC85%) representa a faixa central onde se concentram 85% das simulações calculadas. "
        "Os limites são definidos pelos percentis 7.5% e 92.5%."
    )

    # Gráfico
    doc.add_heading('Distribuição de Velocidades', level=1)
    if os.path.exists(graph_image_path):
        doc.add_picture(graph_image_path, width=Inches(6))

    # Imagens
    doc.add_page_break()
    doc.add_heading('Registro Fotográfico', level=1)

    if original_image_path and os.path.exists(original_image_path):
        doc.add_heading('Imagem Original', level=2)
        doc.add_picture(original_image_path, width=Inches(6))

    if annotated_image_path and os.path.exists(annotated_image_path):
        doc.add_heading('Imagem com Marcações', level=2)
        doc.add_picture(annotated_image_path, width=Inches(6))

    # Adicionar o texto do relatório da aba
    if report_text:
        doc.add_page_break()
        doc.add_heading('Resumo do Relatório da Simulação', level=1)
        doc.add_paragraph(report_text)

    doc.save(filepath)
