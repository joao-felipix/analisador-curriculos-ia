# Analisador de Currículos com IA

Envie um currículo em PDF e a IA analisa o documento:
identifica habilidades profissionais, aponta erros e pontos fracos,
sugere melhorias e compara o currículo com uma descrição de vaga.

## O que demonstra
- Processamento de documentos (extração de texto de PDF com `pypdf`)
- Automação (API que recebe, analisa e salva cada análise em JSON)
- Inteligência artificial (Gemini ou Claude, com análise local de fallback)

## Tecnologias
- **Back-end:** Python + FastAPI
- **Front-end:** React + Vite
- **IA:** Gemini (`gemini-2.5-flash`) ou Claude (`claude-sonnet-4-5`)

## Como rodar

```bash
# Back-end
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn backend.main:app --reload --port 8000

# Front-end (outro terminal)
cd frontend
npm install
npm run dev
```

Abra http://localhost:5173 (o Vite redireciona `/api` para o back-end na porta 8000).

## Chave de IA (opcional)

Sem chave, a **análise local** funciona sozinha: detecta habilidades por
palavras-chave, erros comuns e compatibilidade com a vaga por sobreposição
de termos. Com chave, a IA faz uma análise mais rica.

```bash
cp .env.example .env
# edite o .env com GEMINI_API_KEY ou ANTHROPIC_API_KEY
```

Também dá para colar a chave no formulário, só para aquela análise —
ela **não é salva em disco**.

## API

| Método | Rota | O que faz |
|---|---|---|
| GET | `/api/health` | Saúde do serviço |
| POST | `/api/analyze` | Analisa um PDF (`file`, multipart) + `job_description` opcional + `provider` (`auto`/`gemini`/`claude`/`local`) + `api_key` opcional |
| GET | `/api/analyses` | Lista análises salvas |
| GET | `/api/analyses/{id}` | Uma análise salva |

Documentação interativa: http://localhost:8000/docs

## Exemplo

Gere o currículo de exemplo e envie ele com esta descrição de vaga para testar a comparação:

```bash
.venv/bin/python data/examples/gerar_exemplo.py
# gera data/examples/curriculo-exemplo.pdf

> Auxiliar Administrativo — ensino médio completo, Excel, atendimento ao
> cliente, organização, trabalho em equipe. Desejável: experiência com
> planilhas e sistemas.

## Estrutura

```
backend/
  main.py        # FastAPI: upload, rotas, salvamento das análises
  pdf_utils.py   # extração de texto do PDF
  analyzer.py    # análise local: habilidades, erros, compatibilidade
  ai_client.py   # Gemini / Claude (JSON estruturado)
frontend/        # React + Vite: upload, vaga, resultado, histórico
data/
  analyses/      # análises salvas em JSON
  examples/      # currículo de exemplo
```
