from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
import os

def gerar_relatorio_pdf(filepath, results_data, original_image_path, annotated_image_path, graph_image_path, report_text=""):
    """
    Gera um relatório completo em PDF com os resultados da análise de velocidade.
    """
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Título
    story.append(Paragraph("Relatório de Análise de Velocidade - Monte Carlo", styles['Title']))
    story.append(Spacer(1, 12))

    # Resumo da Metodologia
    story.append(Paragraph("Resumo da Metodologia", styles['Heading2']))
    methodology_text = """
    O cálculo da velocidade é fundamentado na equação <i>Velocidade = Distância / Tempo</i>. 
    Para estimar a incerteza associada, foi aplicada a Simulação de Monte Carlo. 
    Amostras aleatórias para as variáveis <i>Distância</i> e <i>Tempo</i> foram geradas a partir de uma 
    <b>distribuição de probabilidade Normal (Gaussiana)</b>, assumindo que os intervalos de entrada 
    representam aproximadamente 6 desvios padrão (cobertura de 99.7%). A velocidade foi então 
    calculada para cada par de amostras, resultando em uma distribuição de velocidades a partir 
    da qual as estatísticas descritivas e o intervalo de confiança foram derivados.
    """
    story.append(Paragraph(methodology_text, styles['Normal']))
    story.append(Spacer(1, 12))

    # Extração segura dos dados
    stats_kmh = results_data.get('estatisticas_kmh', {})
    stats_ms = results_data.get('estatisticas_ms', {})
    meta = results_data.get('meta', {})
    
    # Tabela de Parâmetros
    story.append(Paragraph("Parâmetros de Entrada", styles['Heading2']))
    data_params = [
        ["Parâmetro", "Valor"],
        ["Distância Medida (Ref)", f"{meta.get('d_medida', 0):.3f} m"],
        ["Distância em Pixels", f"{meta.get('pixel_distance', 0):.2f} px"],
        ["Intervalo de Distância", f"[{meta.get('d_min', 0):.3f}, {meta.get('d_max', 0):.3f}] m"],
        ["Intervalo de Tempo", f"[{meta.get('t_min', 0):.4f}, {meta.get('t_max', 0):.4f}] s"],
        ["Nº Simulações", str(meta.get('n_sim', 0))]
    ]
    
    t_params = Table(data_params, colWidths=[3*inch, 3*inch])
    t_params.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 1, colors.black)
    ]))
    story.append(t_params)
    story.append(Spacer(1, 12))

    # Tabela de Resultados (km/h)
    story.append(Paragraph("Resultados Estatísticos (km/h)", styles['Heading2']))
    data_res_kmh = [
        ["Estatística", "Valor (km/h)"],
        ["Média", f"{stats_kmh.get('media', 0):.2f}"],
        ["Mediana", f"{stats_kmh.get('mediana', 0):.2f}"],
        ["Desvio Padrão", f"{stats_kmh.get('std', 0):.2f}"],
        ["IC 85% Inferior", f"{stats_kmh.get('ic85_inf', 0):.2f}"],
        ["IC 85% Superior", f"{stats_kmh.get('ic85_sup', 0):.2f}"]
    ]
    t_res_kmh = Table(data_res_kmh, colWidths=[3*inch, 3*inch])
    t_res_kmh.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))
    story.append(t_res_kmh)
    story.append(Spacer(1, 12))

    # Tabela de Resultados (m/s)
    story.append(Paragraph("Resultados Estatísticos (m/s)", styles['Heading2']))
    data_res_ms = [
        ["Estatística", "Valor (m/s)"],
        ["Média", f"{stats_ms.get('media', 0):.2f}"],
        ["Mediana", f"{stats_ms.get('mediana', 0):.2f}"],
        ["Desvio Padrão", f"{stats_ms.get('std', 0):.2f}"],
        ["IC 85% Inferior", f"{stats_ms.get('ic85_inf', 0):.2f}"],
        ["IC 85% Superior", f"{stats_ms.get('ic85_sup', 0):.2f}"]
    ]
    t_res_ms = Table(data_res_ms, colWidths=[3*inch, 3*inch])
    t_res_ms.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkcyan),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))
    story.append(t_res_ms)
    story.append(Spacer(1, 12))
    
    # Texto Explicativo
    explanation = """
    O Intervalo de Confiança de 85% (IC85%) representa a faixa central onde se concentram 85% das simulações calculadas.
    Os limites são definidos pelos percentis 7.5% e 92.5%.
    """
    story.append(Paragraph(explanation, styles['Normal']))
    story.append(Spacer(1, 12))

    # Gráfico
    if graph_image_path and os.path.exists(graph_image_path):
        story.append(Paragraph("Distribuição de Velocidades", styles['Heading2']))
        img = RLImage(graph_image_path, width=6*inch, height=4.5*inch, kind='proportional')
        story.append(img)
        story.append(Spacer(1, 12))

    story.append(PageBreak())

    # Imagens
    story.append(Paragraph("Registro Fotográfico", styles['Heading2']))
    
    if original_image_path and os.path.exists(original_image_path):
        story.append(Paragraph("Imagem Original:", styles['Heading3']))
        img_o = RLImage(original_image_path, width=6*inch, height=4*inch, kind='proportional')
        story.append(img_o)
        story.append(Spacer(1, 12))
        
    if annotated_image_path and os.path.exists(annotated_image_path):
        story.append(Paragraph("Imagem com Marcações:", styles['Heading3']))
        img_a = RLImage(annotated_image_path, width=6*inch, height=4*inch, kind='proportional')
        story.append(img_a)

    # Adicionar o texto do relatório da aba
    if report_text:
        story.append(PageBreak())
        story.append(Paragraph("Resumo do Relatório da Simulação", styles['Heading2']))
        # Substituir quebras de linha por <br/> para o Paragraph
        formatted_text = report_text.replace('\n', '<br/>')
        story.append(Paragraph(formatted_text, styles['Normal']))

    doc.build(story)
