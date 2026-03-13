import React, { useState, useEffect } from 'react'
import ConversationFlow from '../components/ConversationFlow'
import useWebSocket from '../hooks/useWebSocket'

export default function Dashboard({ token }) {
  const [events, setEvents] = useState([])
  const { lastMessage } = useWebSocket('dashboard')

  useEffect(() => {
    if (lastMessage) {
      setEvents((prev) => [...prev, lastMessage].slice(-100))
    }
  }, [lastMessage])

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Agent Conversation Dashboard</h2>
      <p style={styles.subtitle}>Real-time view of agent interactions</p>

      <div style={styles.grid}>
        <div style={styles.panel}>
          <h3 style={styles.panelTitle}>Live Events</h3>
          <div style={styles.eventList}>
            {events.length === 0 ? (
              <p style={styles.empty}>No events yet. Start a chat to see agent activity.</p>
            ) : (
              events.map((event, i) => (
                <div key={i} style={styles.event}>
                  <span style={styles.eventType}>{event.type}</span>
                  <span style={styles.eventSession}>{event.session_id?.slice(0, 8)}</span>
                  {event.question && (
                    <p style={styles.eventContent}>{event.question}</p>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        <div style={styles.panel}>
          <h3 style={styles.panelTitle}>Agent Architecture</h3>
          <ConversationFlow />
        </div>
      </div>
    </div>
  )
}

const styles = {
  container: { padding: '20px 0' },
  title: { fontSize: '22px', color: '#1a1a2e' },
  subtitle: { color: '#888', fontSize: '14px', marginBottom: '20px' },
  grid: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' },
  panel: {
    background: '#fff', borderRadius: '12px', padding: '20px',
    boxShadow: '0 2px 10px rgba(0,0,0,0.08)',
  },
  panelTitle: { fontSize: '16px', color: '#1a1a2e', marginBottom: '12px' },
  eventList: { maxHeight: '500px', overflow: 'auto' },
  empty: { color: '#aaa', fontSize: '14px', textAlign: 'center', padding: '40px' },
  event: {
    padding: '8px 12px', borderBottom: '1px solid #f0f0f0', fontSize: '13px',
  },
  eventType: {
    background: '#e0e7ff', color: '#3730a3', padding: '2px 8px',
    borderRadius: '4px', fontSize: '11px', fontWeight: 'bold',
  },
  eventSession: { color: '#888', marginLeft: '8px', fontSize: '11px' },
  eventContent: { marginTop: '4px', color: '#555' },
}
