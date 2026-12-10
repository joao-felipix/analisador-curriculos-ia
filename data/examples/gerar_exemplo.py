"""Gera data/examples/curriculo-exemplo.pdf para testar a plataforma."""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent / "curriculo-exemplo.pdf"

LINES = [
    "João Silva",
    "Auxiliar Administrativo | Recife - PE",
    "joao.silva@email.com | (81) 99999-9999 | linkedin.com/in/joaosilva",
    "",
    "Resumo",
    "Auxiliar administrativo com 2 anos de experiência em atendimento ao cliente,",
    "organização de documentos e planilhas. Busco uma oportunidade em Recife.",
    "",
    "Experiência",
    "Auxiliar Administrativo - Loja Exemplo (2024 - atual)",
    "- Atendimento a 30 clientes por dia e organização de arquivos.",
    "- Controle de planilhas em Excel e emissão de notas.",
    "Estagiário Administrativo - Empresa Teste (2023)",
    "- Apoio ao setor financeiro e arquivamento de documentos.",
    "",
    "Formação",
    "Ensino Médio Completo - Escola Estadual de Recife (2022)",
    "Curso de Excel Básico - 40h (2023)",
    "",
    "Habilidades",
    "Excel, Word, atendimento ao cliente, organização, trabalho em equipe,",
    "comunicação, proatividade.",
]

c = canvas.Canvas(str(OUT), pagesize=A4)
c.setFont("Helvetica-Bold", 16)
y = 780
for line in LINES:
    if line in ("João Silva",):
        c.setFont("Helvetica-Bold", 16)
    elif line in ("Resumo", "Experiência", "Formação", "Habilidades"):
        c.setFont("Helvetica-Bold", 12)
    else:
        c.setFont("Helvetica", 11)
    c.drawString(50, y, line)
    y -= 18
c.save()
print(f"OK: {OUT}")
