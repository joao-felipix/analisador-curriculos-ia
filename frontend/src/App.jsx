import { useEffect, useState } from 'react'
import './App.css'

function List({ title, items, tone }) {
  if (!items?.length) return null
  return (
    <section className={`card ${tone || ''}`}>
      <h3>{title}</h3>
      <ul>{items.map((item, i) => <li key={i}>{item}</li>)}</ul>
    </section>
  )
}

function Chips({ items }) {
  if (!items?.length) return <p className="muted">Nenhuma detectada.</p>
  return <div className="chips">{items.map((s, i) => <span className="chip" key={i}>{s}</span>)}</div>
}

export default function App() {
  const [file, setFile] = useState(null)
  const [job, setJob] = useState('')
  const [provider, setProvider] = useState('auto')
  const [apiKey, setApiKey] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [history, setHistory] = useState([])

  async function loadHistory() {
    try {
      const res = await fetch('/api/analyses')
      const data = await res.json()
      setHistory(data.analyses || [])
    } catch { /* back-end pode não estar rodando */ }
  }
  useEffect(() => { loadHistory() }, [])

  async function analyze(e) {
    e.preventDefault()
    if (!file) { setError('Escolha um currículo em PDF.'); return }
    setLoading(true); setError(''); setResult(null)
    const form = new FormData()
    form.append('file', file)
    form.append('job_description', job)
    form.append('provider', provider)
    form.append('api_key', apiKey)
    try {
      const res = await fetch('/api/analyze', { method: 'POST', body: form })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Erro ao analisar.')
      setResult(data)
      loadHistory()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const score = result?.compatibilidade_vaga?.pontuacao

  return (
    <div className="page">
      <header className="hero">
        <h1>Analisador de Currículos com IA</h1>
        <p>Envie um PDF, receba habilidades, erros, melhorias e a comparação com a vaga.</p>
      </header>

      <main>
        <form className="card form" onSubmit={analyze}>
          <label>
            Currículo em PDF
            <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} />
            {file && <span className="muted">{file.name}</span>}
          </label>

          <label>
            Descrição da vaga (opcional — para comparar)
            <textarea rows="6" value={job} onChange={(e) => setJob(e.target.value)}
              placeholder="Cole aqui a descrição da vaga: cargo, requisitos, habilidades..." />
          </label>

          <div className="row">
            <label>
              IA
              <select value={provider} onChange={(e) => setProvider(e.target.value)}>
                <option value="auto">Automática (Gemini / Claude / local)</option>
                <option value="gemini">Gemini</option>
                <option value="claude">Claude</option>
                <option value="local">Só análise local (sem IA)</option>
              </select>
            </label>
            <label>
              Chave de API (opcional, não é salva)
              <input type="password" value={apiKey} onChange={(e) => setApiKey(e.target.value)}
                placeholder="GEMINI_API_KEY ou ANTHROPIC_API_KEY" />
            </label>
          </div>

          <button type="submit" disabled={loading}>
            {loading ? 'Analisando...' : 'Analisar currículo'}
          </button>
          {error && <p className="error">{error}</p>}
          <p className="muted">Sem chave de IA, a análise local funciona sozinha.</p>
        </form>

        {result && (
          <div className="result">
            <section className="card">
              <h2>Resultado — {result.arquivo}</h2>
              <p>{result.resumo}</p>
              <p className="muted">Fonte da análise: {result.fonte}</p>
              {score !== null && score !== undefined && (
                <div className="score">
                  <strong>Compatibilidade com a vaga: {score}%</strong>
                  <div className="bar"><div style={{ width: `${score}%` }} /></div>
                  <p>{result.compatibilidade_vaga.resumo}</p>
                </div>
              )}
            </section>

            <section className="card">
              <h3>Habilidades técnicas</h3>
              <Chips items={result.habilidades_tecnicas} />
              <h3>Habilidades comportamentais</h3>
              <Chips items={result.habilidades_comportamentais} />
            </section>

            {result.compatibilidade_vaga?.habilidades_faltantes?.length > 0 && (
              <List title="Habilidades da vaga que faltam no currículo"
                items={result.compatibilidade_vaga.habilidades_faltantes} tone="warn" />
            )}
            {result.compatibilidade_vaga?.habilidades_presentes?.length > 0 && (
              <List title="Habilidades da vaga já presentes no currículo"
                items={result.compatibilidade_vaga.habilidades_presentes} tone="good" />
            )}

            <List title="Pontos fortes" items={result.pontos_fortes} tone="good" />
            <List title="Pontos fracos" items={result.pontos_fracos} tone="warn" />
            <List title="Erros e pontos a corrigir" items={result.erros} tone="bad" />
            <List title="Sugestões de melhoria" items={result.melhorias} tone="" />
          </div>
        )}

        {history.length > 0 && (
          <section className="card">
            <h3>Análises anteriores</h3>
            <ul>
              {history.slice(0, 10).map((a) => (
                <li key={a.id}>
                  {a.arquivo} — {a.criado_em?.slice(0, 10)} — fonte: {a.fonte}
                  {a.compatibilidade_vaga?.pontuacao != null && ` — ${a.compatibilidade_vaga.pontuacao}% com a vaga`}
                </li>
              ))}
            </ul>
          </section>
        )}
      </main>
      <footer>Python + FastAPI + React + Gemini/Claude — processamento de documentos e IA.</footer>
    </div>
  )
}
