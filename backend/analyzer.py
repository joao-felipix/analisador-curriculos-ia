"""Análise local (sem IA): funciona mesmo sem chave de API.

Detecta habilidades por palavras-chave, erros comuns de currículo e
compatibilidade com a descrição da vaga por sobreposição de termos.
"""
import re

TECH_SKILLS = [
    "python", "javascript", "typescript", "java", "c#", "c++", "php", "ruby", "go",
    "react", "vue", "angular", "node", "node.js", "next.js", "fastapi", "django",
    "flask", "spring", "laravel", "html", "css", "tailwind", "sql", "mysql",
    "postgresql", "mongodb", "git", "github", "docker", "kubernetes", "aws",
    "azure", "google cloud", "linux", "excel", "power bi", "figma", "photoshop",
    "canva", "capcut", "premiere", "wordpress", "shopify", "sap", "totvs",
    "powerpoint", "word", "scrum", "kanban", "inglês", "espanhol", "inglês intermediário",
    "inglês avançado", "inglês fluente",
]
SOFT_SKILLS = [
    "comunicação", "trabalho em equipe", "liderança", "organização",
    "proatividade", "resolução de problemas", "atenção aos detalhes",
    "adaptabilidade", "gestão de tempo", "negociação", "atendimento ao cliente",
]

STOPWORDS = {
    "para", "com", "uma", "uns", "dos", "das", "que", "são", "ter", "ser",
    "anos", "ano", "experiência", "experiencia", "trabalho", "vaga", "empresa",
    "área", "area", "profissional", "conhecimento", "conhecimentos", "domínio",
    "dominio", "habilidade", "habilidades", "requisitos", "desejável", "desejavel",
    "benefícios", "beneficios", "regime", "presencial", "remoto", "híbrido",
}


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-zà-ú0-9+#.]+", text.lower()))


def _find_skills(text: str):
    low = text.lower()
    tech = [s for s in TECH_SKILLS if s in low]
    soft = [s for s in SOFT_SKILLS if s in low]
    return tech, soft


def _job_terms(job_description: str) -> list[str]:
    terms = []
    for w in re.findall(r"[a-zà-ú]{3,}", job_description.lower()):
        if w not in STOPWORDS and w not in terms:
            terms.append(w)
    return terms


def analyze_locally(text: str, job_description: str = "") -> dict:
    tech, soft = _find_skills(text)
    low = text.lower()
    words = len(text.split())
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    pontos_fortes, pontos_fracos, erros, melhorias = [], [], [], []

    # Contato
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text))
    has_phone = bool(re.search(r"\(?\d{2}\)?\s?\d{4,5}[- ]?\d{4}", text))
    has_linkedin = "linkedin" in low
    if has_email and has_phone:
        pontos_fortes.append("Contato completo: e-mail e telefone presentes.")
    else:
        erros.append("Falta e-mail ou telefone no currículo — o recrutador precisa te achar.")
        melhorias.append("Coloque e-mail, telefone com DDD e cidade no topo do currículo.")

    if has_linkedin:
        pontos_fortes.append("Link do LinkedIn presente.")
    else:
        melhorias.append("Adicione o link do LinkedIn (ou do portfólio/GitHub, se tiver).")

    # Resumo / objetivo
    if any(k in low for k in ("resumo", "objetivo", "perfil profissional", "sobre mim")):
        pontos_fortes.append("Tem resumo ou objetivo profissional.")
    else:
        pontos_fracos.append("Sem resumo no início — o recrutador não sabe em 5 segundos o que você faz.")
        melhorias.append("Adicione um resumo de 2 a 3 linhas: o que você faz, sua experiência e o que procura.")

    # Experiência
    if any(k in low for k in ("experiência", "experiencia", "trabalhei", "atuo", "atuei")):
        pontos_fortes.append("Experiências profissionais descritas.")
    else:
        pontos_fracos.append("Nenhuma experiência descrita — inclua até trabalhos informais, bicos e voluntariado.")
        melhorias.append("Liste cada experiência com cargo, empresa, período e 2 a 3 resultados (não só tarefas).")

    # Números / resultados
    if re.search(r"\d+\s?%", text) or re.search(r"r\$\s?\d", text.lower()) or re.search(r"\d+\s+(clientes|vendas|pessoas|pedidos|dias|mês|meses|ano|anos)", low):
        pontos_fortes.append("Usa números e resultados — isso chama atenção do recrutador.")
    else:
        melhorias.append("Coloque números onde der: 'atendi 30 clientes por dia', 'reduzi o tempo em 20%'.")

    # Tamanho
    if words < 150:
        pontos_fracos.append(f"Currículo muito curto ({words} palavras) — parece incompleto.")
        melhorias.append("Detalhe mais suas experiências e habilidades; 1 página bem preenchida é o ideal.")
    elif words > 800:
        pontos_fracos.append(f"Currículo muito longo ({words} palavras) — recrutador lê rápido.")
        melhorias.append("Corte para 1 página: tire informações antigas ou pouco relevantes para a vaga.")
    else:
        pontos_fortes.append(f"Tamanho adequado ({words} palavras).")

    # Formação
    if any(k in low for k in ("ensino médio", "ensino superior", "graduação", "técnico", "curso")):
        pontos_fortes.append("Formação ou cursos informados.")
    else:
        pontos_fracos.append("Formação escolar/cursos não informados.")
        melhorias.append("Informe sua escolaridade e cursos, mesmo que em andamento.")

    if not tech:
        pontos_fracos.append("Nenhuma habilidade técnica clara foi detectada.")
        melhorias.append("Liste suas ferramentas e tecnologias (ex.: Excel, Python, CapCut) numa seção 'Habilidades'.")
    if not soft:
        melhorias.append("Inclua 2 ou 3 habilidades comportamentais com exemplo: 'trabalho em equipe — liderei...'.")

    # Erros de digitação comuns / formatação
    if "  " in text or text.count("\n\n") > 10:
        erros.append("Possíveis problemas de formatação/espaços — revise antes de enviar.")
    if re.search(r"\b(vc|pq|tbm|blz)\b", low):
        erros.append("Linguagem informal detectada (vc, pq, tbm) — use linguagem formal no currículo.")
    if not erros:
        erros.append("Nenhum erro grave de contato ou linguagem informal detectado (revisão humana ainda é recomendada).")

    # Compatibilidade com a vaga
    compat = {"pontuacao": None, "habilidades_presentes": [], "habilidades_faltantes": [], "resumo": "Envie a descrição da vaga para comparar."}
    if job_description.strip():
        terms = _job_terms(job_description)
        cv_words = _words(text)
        presentes = [t for t in terms if t in cv_words]
        faltantes = [t for t in terms if t not in cv_words]
        score = round(100 * len(presentes) / max(len(terms), 1)) if terms else 0
        # Habilidades da vaga que aparecem no CV
        job_tech = [s for s in TECH_SKILLS if s in job_description.lower()]
        presentes_tech = [s for s in job_tech if s in low]
        faltantes_tech = [s for s in job_tech if s not in low]
        compat = {
            "pontuacao": score,
            "habilidades_presentes": presentes_tech,
            "habilidades_faltantes": faltantes_tech,
            "termos_da_vaga_encontrados": presentes[:15],
            "termos_da_vaga_faltando": faltantes[:15],
            "resumo": (
                f"Compatibilidade de {score}% com a descrição da vaga "
                f"({len(presentes)} de {len(terms)} termos encontrados)."
            ),
        }
        if score >= 70:
            pontos_fortes.append(f"Boa compatibilidade com a vaga ({score}%).")
        elif score >= 40:
            pontos_fracos.append(f"Compatibilidade média com a vaga ({score}%) — faltam termos importantes.")
        else:
            pontos_fracos.append(f"Compatibilidade baixa com a vaga ({score}%) — ajuste o currículo para a vaga.")
            melhorias.append("Use palavras da descrição da vaga no seu currículo (só as que você realmente sabe).")

    resumo = (
        f"Currículo com {words} palavras e {len(tech)} habilidades técnicas detectadas. "
        + ("Contato completo. " if has_email and has_phone else "Contato incompleto. ")
        + (compat["resumo"] if job_description.strip() else "")
    )

    return {
        "resumo": resumo.strip(),
        "habilidades_tecnicas": tech,
        "habilidades_comportamentais": soft,
        "pontos_fortes": pontos_fortes,
        "pontos_fracos": pontos_fracos,
        "erros": erros,
        "melhorias": melhorias,
        "compatibilidade_vaga": compat,
        "fonte": "local",
    }
