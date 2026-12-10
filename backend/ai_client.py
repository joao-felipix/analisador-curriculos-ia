"""Chamadas de IA (Gemini / Claude) para análise de currículo.

A chave nunca é salva em disco: vem do .env ou da requisição,
só para aquela análise. Sem chave, o back-end usa a análise local
(backend/analyzer.py) — a IA é um reforço, não uma dependência.
"""
import json
import os
import re

import httpx

SYSTEM_PROMPT = """Você é um recrutador experiente que analisa currículos em português.
Responda SOMENTE com JSON válido, sem markdown, sem ```, com exatamente estas chaves:
{
  "resumo": "resumo em 2-3 frases",
  "habilidades_tecnicas": ["..."],
  "habilidades_comportamentais": ["..."],
  "pontos_fortes": ["..."],
  "pontos_fracos": ["..."],
  "erros": ["erros de contato, gramática, formatação ou informações faltando"],
  "melhorias": ["sugestões práticas e específicas"],
  "compatibilidade_vaga": {
    "pontuacao": 0,
    "habilidades_presentes": ["..."],
    "habilidades_faltantes": ["..."],
    "resumo": "frase explicando a compatibilidade"
  }
}
Se não houver descrição de vaga, use pontuacao null e resumo explicando isso.
Seja direto, em português, e não invente informações que não estão no currículo.
"""


def _clean_json(text: str) -> dict | None:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except Exception:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                return None
        return None


async def _call_gemini(prompt: str, api_key: str) -> dict | None:
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": prompt}]}],
    }
    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(url, params={"key": api_key}, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return _clean_json(data["candidates"][0]["content"]["parts"][0]["text"])


async def _call_claude(prompt: str, api_key: str) -> dict | None:
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5"),
        "max_tokens": 4096,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": prompt}],
    }
    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return _clean_json(data["content"][0]["text"])


async def analyze_with_ai(text: str, job_description: str, provider: str = "auto",
                          api_key: str | None = None) -> dict | None:
    """Retorna o dict da IA, ou None se não houver chave / se falhar."""
    prompt = f"Analise este currículo:\n\n{text[:12000]}\n\n"
    if job_description.strip():
        prompt += f"Compare com esta descrição de vaga:\n{job_description[:6000]}\n"
    else:
        prompt += "Não há descrição de vaga para comparar.\n"

    key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    if provider == "gemini":
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key:
            return None
        try:
            out = await _call_gemini(prompt, key)
            return {**out, "fonte": "gemini"} if out else None
        except Exception:
            return None
    if provider == "claude":
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not key:
            return None
        try:
            out = await _call_claude(prompt, key)
            return {**out, "fonte": "claude"} if out else None
        except Exception:
            return None

    # auto: tenta Gemini, depois Claude
    if api_key or os.getenv("GEMINI_API_KEY"):
        try:
            out = await _call_gemini(prompt, api_key or os.getenv("GEMINI_API_KEY"))
            if out:
                return {**out, "fonte": "gemini"}
        except Exception:
            pass
    if api_key or os.getenv("ANTHROPIC_API_KEY"):
        try:
            out = await _call_claude(prompt, api_key or os.getenv("ANTHROPIC_API_KEY"))
            if out:
                return {**out, "fonte": "claude"}
        except Exception:
            pass
    return None
