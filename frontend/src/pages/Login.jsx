import React, { useState } from 'react'

export default function Login({ onLogin }) {
  const [isRegister, setIsRegister] = useState(false)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      if (isRegister) {
        const res = await fetch('/api/auth/register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username, password, display_name: displayName || username }),
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.detail || 'Registration failed')
        onLogin(data)
      } else {
        const formData = new URLSearchParams()
        formData.append('username', username)
        formData.append('password', password)
        const res = await fetch('/api/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: formData,
        })
        const data = await res.json()
        if (!res.ok) throw new Error(data.detail || 'Login failed')
        onLogin(data)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h1 style={styles.title}>Research Assistant</h1>
        <p style={styles.subtitle}>Multi-Agent CPA Literature Analysis</p>

        <form onSubmit={handleSubmit} style={styles.form}>
          <input
            type="text" placeholder="Username" value={username}
            onChange={(e) => setUsername(e.target.value)}
            style={styles.input} required
          />
          <input
            type="password" placeholder="Password" value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={styles.input} required
          />
          {isRegister && (
            <input
              type="text" placeholder="Display Name (optional)" value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
              style={styles.input}
            />
          )}
          {error && <div style={styles.error}>{error}</div>}
          <button type="submit" style={styles.button} disabled={loading}>
            {loading ? 'Please wait...' : isRegister ? 'Register' : 'Login'}
          </button>
        </form>

        <button onClick={() => setIsRegister(!isRegister)} style={styles.toggle}>
          {isRegister ? 'Already have an account? Login' : 'Need an account? Register'}
        </button>
      </div>
    </div>
  )
}

const styles = {
  container: {
    display: 'flex', justifyContent: 'center', alignItems: 'center',
    minHeight: '80vh',
  },
  card: {
    background: '#fff', padding: '40px', borderRadius: '12px',
    boxShadow: '0 4px 20px rgba(0,0,0,0.1)', width: '400px', textAlign: 'center',
  },
  title: { fontSize: '24px', color: '#1a1a2e', marginBottom: '4px' },
  subtitle: { fontSize: '14px', color: '#888', marginBottom: '30px' },
  form: { display: 'flex', flexDirection: 'column', gap: '12px' },
  input: {
    padding: '12px', border: '1px solid #ddd', borderRadius: '6px',
    fontSize: '14px', outline: 'none',
  },
  button: {
    padding: '12px', background: '#e94560', color: '#fff', border: 'none',
    borderRadius: '6px', fontSize: '16px', cursor: 'pointer', fontWeight: 'bold',
  },
  error: { color: '#e94560', fontSize: '13px' },
  toggle: {
    background: 'none', border: 'none', color: '#888', cursor: 'pointer',
    marginTop: '16px', fontSize: '13px',
  },
}
