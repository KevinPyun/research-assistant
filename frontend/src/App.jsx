import React, { useState, useEffect } from 'react'
import { BrowserRouter, Routes, Route, Navigate, Link, useNavigate } from 'react-router-dom'
import Login from './pages/Login'
import Chat from './pages/Chat'
import Dashboard from './pages/Dashboard'
import History from './pages/History'

function NavBar({ user, onLogout }) {
  return (
    <nav style={styles.nav}>
      <div style={styles.navLeft}>
        <span style={styles.logo}>Research Assistant</span>
        <Link to="/chat" style={styles.navLink}>Chat</Link>
        <Link to="/dashboard" style={styles.navLink}>Dashboard</Link>
        <Link to="/history" style={styles.navLink}>History</Link>
      </div>
      <div style={styles.navRight}>
        <span style={styles.userName}>{user.display_name}</span>
        <button onClick={onLogout} style={styles.logoutBtn}>Logout</button>
      </div>
    </nav>
  )
}

function ProtectedRoute({ children, user }) {
  if (!user) return <Navigate to="/login" replace />
  return children
}

export default function App() {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(localStorage.getItem('token'))

  useEffect(() => {
    if (token) {
      fetch('/api/auth/me', {
        headers: { Authorization: `Bearer ${token}` },
      })
        .then((r) => (r.ok ? r.json() : Promise.reject()))
        .then(setUser)
        .catch(() => {
          localStorage.removeItem('token')
          setToken(null)
        })
    }
  }, [token])

  const handleLogin = (data) => {
    localStorage.setItem('token', data.access_token)
    setToken(data.access_token)
    setUser(data.user)
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
  }

  return (
    <BrowserRouter>
      {user && <NavBar user={user} onLogout={handleLogout} />}
      <div style={styles.main}>
        <Routes>
          <Route path="/login" element={
            user ? <Navigate to="/chat" replace /> : <Login onLogin={handleLogin} />
          } />
          <Route path="/chat" element={
            <ProtectedRoute user={user}><Chat token={token} user={user} /></ProtectedRoute>
          } />
          <Route path="/dashboard" element={
            <ProtectedRoute user={user}><Dashboard token={token} /></ProtectedRoute>
          } />
          <Route path="/history" element={
            <ProtectedRoute user={user}><History token={token} /></ProtectedRoute>
          } />
          <Route path="*" element={<Navigate to={user ? "/chat" : "/login"} replace />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

const styles = {
  nav: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '12px 24px', background: '#1a1a2e', color: '#fff',
  },
  navLeft: { display: 'flex', alignItems: 'center', gap: '20px' },
  navRight: { display: 'flex', alignItems: 'center', gap: '12px' },
  logo: { fontSize: '18px', fontWeight: 'bold', color: '#e94560' },
  navLink: { color: '#ccc', textDecoration: 'none', fontSize: '14px' },
  userName: { fontSize: '14px', color: '#aaa' },
  logoutBtn: {
    background: 'transparent', border: '1px solid #555', color: '#ccc',
    padding: '4px 12px', borderRadius: '4px', cursor: 'pointer', fontSize: '13px',
  },
  main: { maxWidth: '1200px', margin: '0 auto', padding: '20px' },
}
