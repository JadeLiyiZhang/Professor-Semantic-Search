import React, { useState } from 'react'
import { searchProfessors } from './api'

export default function App() {
  const [q, setQ] = useState('male professor in AI')
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState([])
  const [error, setError] = useState('')

  const onSearch = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const data = await searchProfessors(q)
      setResults(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 820, margin: '48px auto', padding: '0 16px', fontFamily: 'system-ui, -apple-system, Segoe UI, Roboto' }}>
      <h1 style={{ fontSize: 28, marginBottom: 8 }}>Search for Professors</h1>
      <p style={{ color: '#555', marginTop: 0 }}>
        For example: <code>male professor in AI</code>, <code>female NLP professor</code>, <code>robotics expert</code>
      </p>

      <form onSubmit={onSearch} style={{ display: 'flex', gap: 8, marginTop: 16 }}>
        <input
          value={q}
          onChange={e => setQ(e.target.value)}
          placeholder="Type your query…"
          style={{ flex: 1, padding: '12px 14px', fontSize: 16, border: '1px solid #ccc', borderRadius: 10 }}
        />
        <button type="submit" style={{ padding: '12px 16px', fontSize: 16, borderRadius: 10, border: '1px solid #333', background: '#111', color: '#fff' }}>
          {loading ? 'Searching…' : 'Search'}
        </button>
      </form>

      {error && <div style={{ color: 'crimson', marginTop: 12 }}>{error}</div>}

      <div style={{ marginTop: 24, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        {results.map((r) => (
          <div key={r.id} style={{ border: '1px solid #ddd', borderRadius: 12, padding: 14 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
              <h3 style={{ margin: 0 }}>{r.name}</h3>
              <span style={{ fontSize: 12, color: '#666' }}>score {r.score.toFixed(3)}</span>
            </div>
            <div style={{ marginTop: 6, color: '#333' }}>
              <div><b>Gender:</b> {r.gender}</div>
              <div><b>Field:</b> {r.field}</div>
              <div style={{ marginTop: 6 }}>
                <b>Research Areas:</b>
                <ul style={{ margin: '6px 0 0 18px' }}>
                  {r.research_areas.map((t, idx) => <li key={idx}>{t}</li>)}
                </ul>
              </div>
            </div>
          </div>
        ))}
      </div>

      {!loading && results.length === 0 && (
        <div style={{ color: '#888', marginTop: 16 }}>
          No results. Try queries like: <code>female NLP professor</code>, <code>robotics expert</code>, <code>computer vision male professor</code>
        </div>
      )}
    </div>
  )
}
