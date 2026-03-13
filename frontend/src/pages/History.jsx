import React, { useState, useEffect } from 'react'

export default function History({ token }) {
  const [logs, setLogs] = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch('/api/history', {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((r) => r.json())
      .then(setLogs)
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [token])

  const loadDetail = async (id) => {
    const res = await fetch(`/api/history/${id}`, {
      headers: { Authorization: `Bearer ${token}` },
    })
    const data = await res.json()
    setSelected(data)
  }

  if (loading) return <p>Loading history...</p>

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Q&A History</h2>

      <div style={styles.grid}>
        <div style={styles.listPanel}>
          {logs.length === 0 ? (
            <p style={styles.empty}>No conversations yet.</p>
          ) : (
            logs.map((log) => (
              <div
                key={log.id}
                onClick={() => loadDetail(log.id)}
                style={{
                  ...styles.logItem,
                  ...(selected?.id === log.id ? styles.logItemActive : {}),
                }}
              >
                <div style={styles.logQuestion}>{log.question}</div>
                <div style={styles.logDate}>
                  {new Date(log.created_at).toLocaleString()}
                </div>
              </div>
            ))
          )}
        </div>

        <div style={styles.detailPanel}>
          {selected ? (
            <>
              <h3 style={styles.detailTitle}>Question</h3>
              <p style={styles.detailText}>{selected.question}</p>

              <h3 style={{ ...styles.detailTitle, marginTop: '20px' }}>Answer</h3>
              <div style={styles.detailAnswer}>
                {selected.answer?.split('\n').map((line, i) => (
                  <p key={i} style={{ margin: '2px 0' }}>{line}</p>
                ))}
              </div>

              {selected.sources?.length > 0 && (
                <>
                  <h3 style={{ ...styles.detailTitle, marginTop: '20px' }}>Sources</h3>
                  <ul style={styles.sourceList}>
                    {selected.sources.map((s, i) => (
                      <li key={i} style={styles.sourceItem}>
                        {s.authors} ({s.year}) - {s.filename}
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </>
          ) : (
            <p style={styles.empty}>Select a conversation to view details.</p>
          )}
        </div>
      </div>
    </div>
  )
}

const styles = {
  container: { padding: '20px 0' },
  title: { fontSize: '22px', color: '#1a1a2e', marginBottom: '16px' },
  grid: { display: 'grid', gridTemplateColumns: '350px 1fr', gap: '16px', height: 'calc(100vh - 160px)' },
  listPanel: {
    background: '#fff', borderRadius: '12px', overflow: 'auto',
    boxShadow: '0 2px 10px rgba(0,0,0,0.08)',
  },
  logItem: {
    padding: '14px 16px', borderBottom: '1px solid #f0f0f0', cursor: 'pointer',
  },
  logItemActive: { background: '#f0f4ff', borderLeft: '3px solid #e94560' },
  logQuestion: { fontSize: '14px', color: '#333', lineHeight: '1.4' },
  logDate: { fontSize: '11px', color: '#aaa', marginTop: '4px' },
  detailPanel: {
    background: '#fff', borderRadius: '12px', padding: '24px', overflow: 'auto',
    boxShadow: '0 2px 10px rgba(0,0,0,0.08)',
  },
  detailTitle: { fontSize: '14px', fontWeight: 'bold', color: '#888', textTransform: 'uppercase' },
  detailText: { fontSize: '15px', color: '#333', marginTop: '8px' },
  detailAnswer: { fontSize: '14px', color: '#333', lineHeight: '1.7', marginTop: '8px', whiteSpace: 'pre-wrap' },
  sourceList: { marginTop: '8px', paddingLeft: '20px' },
  sourceItem: { fontSize: '13px', color: '#555', marginBottom: '4px' },
  empty: { color: '#aaa', textAlign: 'center', padding: '40px', fontSize: '14px' },
}
