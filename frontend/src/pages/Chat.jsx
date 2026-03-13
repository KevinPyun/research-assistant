import React, { useState, useRef, useEffect } from 'react'
import AgentLogPanel from '../components/AgentLogPanel'
import FeedbackWidget from '../components/FeedbackWidget'

const AGENT_LABELS = {
  literature: { name: 'Literature Agent', icon: '📚', color: '#4a90d9' },
  theory: { name: 'Theory Agent', icon: '🧠', color: '#e67e22' },
  polymathis: { name: 'Polymathis Agent', icon: '🔬', color: '#27ae60' },
}

function AgentProgress({ agents }) {
  return (
    <div style={progressStyles.container}>
      {Object.entries(AGENT_LABELS).map(([key, { name, icon, color }]) => {
        const status = agents[key]
        const isDone = status === 'done'
        const isError = status === 'error'
        return (
          <div key={key} style={{
            ...progressStyles.agent,
            borderLeft: `3px solid ${isDone ? color : isError ? '#e74c3c' : '#ddd'}`,
            opacity: isDone || isError ? 1 : 0.5,
          }}>
            <span style={progressStyles.icon}>{icon}</span>
            <span style={progressStyles.name}>{name}</span>
            <span style={{
              ...progressStyles.badge,
              background: isDone ? color : isError ? '#e74c3c' : '#eee',
              color: isDone || isError ? '#fff' : '#999',
            }}>
              {isDone ? 'Done' : isError ? 'Error' : 'Working...'}
            </span>
          </div>
        )
      })}
    </div>
  )
}

export default function Chat({ token, user }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [agentLogs, setAgentLogs] = useState([])
  const [showLogs, setShowLogs] = useState(true)
  const [agentStatus, setAgentStatus] = useState({}) // { literature: 'done'|'working'|'error', ... }
  const [streamingText, setStreamingText] = useState('')
  const [statusMessage, setStatusMessage] = useState('')
  const messagesEndRef = useRef(null)
  const abortRef = useRef(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingText])

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const question = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setLoading(true)
    setAgentLogs([])
    setAgentStatus({ literature: 'working', theory: 'working', polymathis: 'working' })
    setStreamingText('')
    setStatusMessage('3개 전문 에이전트에 질문을 전달합니다...')

    const controller = new AbortController()
    abortRef.current = controller

    try {
      const res = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ question }),
        signal: controller.signal,
      })

      if (!res.ok) {
        const errText = await res.text()
        throw new Error(`Server error (${res.status}): ${errText.slice(0, 200)}`)
      }

      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let fullSynthesis = ''
      let qaId = null

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue
          const raw = line.slice(6).trim()
          if (!raw) continue

          let evt
          try { evt = JSON.parse(raw) } catch { continue }

          switch (evt.event) {
            case 'status':
              setStatusMessage(evt.message || '')
              break
            case 'agent_done':
              setAgentStatus((prev) => ({ ...prev, [evt.agent]: 'done' }))
              setStatusMessage(`${evt.display_name} 완료 (${evt.done_count}/3)`)
              break
            case 'agent_error':
              setAgentStatus((prev) => ({ ...prev, [evt.agent]: 'error' }))
              break
            case 'synthesis_chunk':
              fullSynthesis += evt.text
              setStreamingText(fullSynthesis)
              setStatusMessage('')
              break
            case 'done':
              fullSynthesis = evt.answer || fullSynthesis
              setAgentLogs(evt.agent_logs || [])
              break
            case 'saved':
              qaId = evt.qa_id
              break
          }
        }
      }

      // Finalize
      setStreamingText('')
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: fullSynthesis,
          sources: [],
          qa_id: qaId,
        },
      ])
    } catch (err) {
      if (err.name !== 'AbortError') {
        setStreamingText('')
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: `Error: ${err.message}`, isError: true },
        ])
      }
    } finally {
      setLoading(false)
      setAgentStatus({})
      setStatusMessage('')
      abortRef.current = null
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div style={styles.container}>
      <div style={styles.chatPanel}>
        <div style={styles.header}>
          <h2 style={styles.headerTitle}>Kevin Agent</h2>
          <span style={styles.headerSub}>CPA Research Orchestrator</span>
          <button onClick={() => setShowLogs(!showLogs)} style={styles.toggleBtn}>
            {showLogs ? 'Hide' : 'Show'} Agent Logs
          </button>
        </div>

        <div style={styles.messages}>
          {messages.length === 0 && !loading && (
            <div style={styles.welcome}>
              <h3>Welcome, {user.display_name}!</h3>
              <p style={{ marginTop: '8px', color: '#888' }}>
                Ask a research question about Corporate Political Activity (CPA).
              </p>
              <p style={{ marginTop: '4px', color: '#aaa', fontSize: '13px' }}>
                Kevin will coordinate with Literature, Theory, and Polymathis agents.
              </p>
              <div style={styles.suggestions}>
                {[
                  'What are the key theoretical gaps in CPA research?',
                  'How do emerging firms engage in political activity differently from established firms?',
                  'What cross-disciplinary insights from political science could enhance CPA research?',
                ].map((q, i) => (
                  <button key={i} onClick={() => setInput(q)} style={styles.suggestion}>{q}</button>
                ))}
              </div>
            </div>
          )}

          {messages.map((msg, i) => (
            <div key={i} style={{
              ...styles.message,
              ...(msg.role === 'user' ? styles.userMsg : styles.assistantMsg),
              ...(msg.isError ? { borderLeft: '3px solid #e94560' } : {}),
            }}>
              <div style={styles.msgRole}>
                {msg.role === 'user' ? user.display_name : 'Kevin'}
              </div>
              <div style={styles.msgContent}>
                {msg.content.split('\n').map((line, j) => (
                  <p key={j} style={{ margin: '2px 0' }}>{line}</p>
                ))}
              </div>
              {msg.role === 'assistant' && msg.qa_id && !msg.isError && (
                <FeedbackWidget qaId={msg.qa_id} token={token} />
              )}
            </div>
          ))}

          {/* Live streaming area */}
          {loading && (
            <div style={{ ...styles.message, ...styles.assistantMsg }}>
              <div style={styles.msgRole}>Kevin</div>

              {/* Agent progress indicators */}
              {Object.keys(agentStatus).length > 0 && (
                <AgentProgress agents={agentStatus} />
              )}

              {/* Status message */}
              {statusMessage && (
                <div style={styles.statusMsg}>
                  <span style={styles.spinner} />
                  {statusMessage}
                </div>
              )}

              {/* Streaming synthesis text */}
              {streamingText && (
                <div style={styles.msgContent}>
                  {streamingText.split('\n').map((line, j) => (
                    <p key={j} style={{ margin: '2px 0' }}>{line}</p>
                  ))}
                  <span style={styles.cursor}>|</span>
                </div>
              )}

              {!streamingText && !statusMessage && (
                <div style={styles.loading}>Consulting agents...</div>
              )}
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div style={styles.inputArea}>
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a research question... (Enter to send)"
            style={styles.textarea}
            rows={2}
          />
          <button onClick={sendMessage} disabled={loading || !input.trim()} style={styles.sendBtn}>
            Send
          </button>
        </div>
      </div>

      {showLogs && agentLogs.length > 0 && (
        <div style={styles.logPanel}>
          <AgentLogPanel logs={agentLogs} />
        </div>
      )}
    </div>
  )
}

const progressStyles = {
  container: {
    display: 'flex', flexDirection: 'column', gap: '6px',
    marginBottom: '12px', padding: '8px 0',
  },
  agent: {
    display: 'flex', alignItems: 'center', gap: '8px',
    padding: '6px 10px', borderRadius: '6px',
    background: '#f9f9f9', transition: 'all 0.3s',
  },
  icon: { fontSize: '16px' },
  name: { flex: 1, fontSize: '13px', color: '#333' },
  badge: {
    fontSize: '11px', padding: '2px 8px', borderRadius: '10px',
    fontWeight: 'bold',
  },
}

const styles = {
  container: { display: 'flex', gap: '16px', height: 'calc(100vh - 100px)' },
  chatPanel: {
    flex: 1, display: 'flex', flexDirection: 'column',
    background: '#fff', borderRadius: '12px', overflow: 'hidden',
    boxShadow: '0 2px 10px rgba(0,0,0,0.08)',
  },
  header: {
    display: 'flex', alignItems: 'center', gap: '12px',
    padding: '16px 20px', borderBottom: '1px solid #eee',
  },
  headerTitle: { fontSize: '18px', color: '#1a1a2e' },
  headerSub: { fontSize: '13px', color: '#888', flex: 1 },
  toggleBtn: {
    background: '#f0f0f0', border: 'none', padding: '6px 12px',
    borderRadius: '4px', cursor: 'pointer', fontSize: '12px',
  },
  messages: { flex: 1, overflow: 'auto', padding: '20px' },
  welcome: { textAlign: 'center', padding: '40px 20px' },
  suggestions: {
    display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '20px',
  },
  suggestion: {
    background: '#f8f8ff', border: '1px solid #e0e0ff', padding: '10px 16px',
    borderRadius: '8px', cursor: 'pointer', fontSize: '13px',
    textAlign: 'left', color: '#333',
  },
  message: { padding: '12px 16px', borderRadius: '8px', marginBottom: '12px' },
  userMsg: { background: '#f0f4ff', marginLeft: '40px' },
  assistantMsg: { background: '#fafafa', marginRight: '40px' },
  msgRole: { fontSize: '12px', fontWeight: 'bold', color: '#888', marginBottom: '4px' },
  msgContent: { fontSize: '14px', lineHeight: '1.6', color: '#333', whiteSpace: 'pre-wrap' },
  loading: { color: '#888', fontStyle: 'italic', fontSize: '14px' },
  statusMsg: {
    display: 'flex', alignItems: 'center', gap: '8px',
    color: '#666', fontSize: '13px', padding: '6px 0',
    fontStyle: 'italic',
  },
  spinner: {
    display: 'inline-block', width: '12px', height: '12px',
    border: '2px solid #ddd', borderTop: '2px solid #e94560',
    borderRadius: '50%', animation: 'spin 0.8s linear infinite',
  },
  cursor: {
    display: 'inline', color: '#e94560', fontWeight: 'bold',
    animation: 'blink 1s step-end infinite',
  },
  inputArea: {
    display: 'flex', gap: '8px', padding: '16px',
    borderTop: '1px solid #eee',
  },
  textarea: {
    flex: 1, padding: '10px', border: '1px solid #ddd', borderRadius: '8px',
    fontSize: '14px', resize: 'none', outline: 'none', fontFamily: 'inherit',
  },
  sendBtn: {
    padding: '10px 24px', background: '#e94560', color: '#fff', border: 'none',
    borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold', fontSize: '14px',
    alignSelf: 'flex-end',
  },
  logPanel: {
    width: '380px', background: '#fff', borderRadius: '12px', overflow: 'auto',
    boxShadow: '0 2px 10px rgba(0,0,0,0.08)',
  },
}
