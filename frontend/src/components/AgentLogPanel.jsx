import React, { useState } from 'react'

const AGENT_COLORS = {
  kevin: '#e94560',
  literature: '#3b82f6',
  theory: '#10b981',
  polymathis: '#8b5cf6',
}

export default function AgentLogPanel({ logs }) {
  const [expandedAgent, setExpandedAgent] = useState(null)

  return (
    <div style={styles.container}>
      <h3 style={styles.title}>Agent Conversation Log</h3>

      {logs.map((agentLog, i) => {
        const agentName = agentLog.agent
        const entries = agentLog.log || []
        const isExpanded = expandedAgent === agentName
        const color = AGENT_COLORS[agentName] || '#888'

        return (
          <div key={i} style={styles.agentSection}>
            <div
              onClick={() => setExpandedAgent(isExpanded ? null : agentName)}
              style={styles.agentHeader}
            >
              <span style={{ ...styles.agentDot, background: color }} />
              <span style={styles.agentName}>{agentName}</span>
              <span style={styles.entryCount}>{entries.length} events</span>
              <span style={styles.arrow}>{isExpanded ? '\u25BC' : '\u25B6'}</span>
            </div>

            {isExpanded && (
              <div style={styles.entries}>
                {entries.map((entry, j) => (
                  <div key={j} style={styles.entry}>
                    <div style={styles.entryHeader}>
                      <span style={{
                        ...styles.eventType,
                        background: getEventColor(entry.event_type),
                      }}>
                        {entry.event_type}
                      </span>
                      <span style={styles.timestamp}>
                        {entry.timestamp ? new Date(entry.timestamp).toLocaleTimeString() : ''}
                      </span>
                    </div>
                    <div style={styles.entryContent}>
                      {(entry.content || '').slice(0, 500)}
                      {(entry.content || '').length > 500 ? '...' : ''}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

function getEventColor(type) {
  const colors = {
    query_received: '#dbeafe',
    retrieval: '#d1fae5',
    response: '#fef3c7',
    dispatching: '#e0e7ff',
    orchestration_start: '#fce7f3',
    synthesis_start: '#fdf4ff',
    synthesis_complete: '#ecfdf5',
    agent_response: '#fef9c3',
  }
  return colors[type] || '#f3f4f6'
}

const styles = {
  container: { padding: '16px' },
  title: { fontSize: '14px', color: '#1a1a2e', marginBottom: '12px' },
  agentSection: { marginBottom: '8px', borderRadius: '8px', border: '1px solid #eee', overflow: 'hidden' },
  agentHeader: {
    display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 12px',
    cursor: 'pointer', background: '#fafafa',
  },
  agentDot: { width: '8px', height: '8px', borderRadius: '50%' },
  agentName: { fontSize: '13px', fontWeight: 'bold', flex: 1, textTransform: 'capitalize' },
  entryCount: { fontSize: '11px', color: '#aaa' },
  arrow: { fontSize: '10px', color: '#aaa' },
  entries: { padding: '8px' },
  entry: { padding: '8px', borderBottom: '1px solid #f5f5f5' },
  entryHeader: { display: 'flex', justifyContent: 'space-between', marginBottom: '4px' },
  eventType: {
    fontSize: '10px', padding: '2px 6px', borderRadius: '3px',
    fontWeight: 'bold', textTransform: 'uppercase',
  },
  timestamp: { fontSize: '10px', color: '#aaa' },
  entryContent: { fontSize: '12px', color: '#555', lineHeight: '1.5', whiteSpace: 'pre-wrap' },
}
