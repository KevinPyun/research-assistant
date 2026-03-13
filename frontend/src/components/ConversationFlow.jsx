import React from 'react'

export default function ConversationFlow() {
  return (
    <div style={styles.container}>
      <svg viewBox="0 0 400 300" style={{ width: '100%', height: '280px' }}>
        {/* User */}
        <rect x="150" y="10" width="100" height="40" rx="8" fill="#f0f4ff" stroke="#3b82f6" />
        <text x="200" y="35" textAnchor="middle" fontSize="12" fill="#333">User</text>

        {/* Arrow to Kevin */}
        <line x1="200" y1="50" x2="200" y2="80" stroke="#ccc" strokeWidth="2" markerEnd="url(#arrow)" />

        {/* Kevin */}
        <rect x="130" y="80" width="140" height="40" rx="8" fill="#fce7f3" stroke="#e94560" strokeWidth="2" />
        <text x="200" y="105" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#e94560">Kevin (Orchestrator)</text>

        {/* Arrows to agents */}
        <line x1="155" y1="120" x2="70" y2="170" stroke="#ccc" strokeWidth="1.5" markerEnd="url(#arrow)" />
        <line x1="200" y1="120" x2="200" y2="170" stroke="#ccc" strokeWidth="1.5" markerEnd="url(#arrow)" />
        <line x1="245" y1="120" x2="330" y2="170" stroke="#ccc" strokeWidth="1.5" markerEnd="url(#arrow)" />

        {/* Literature Agent */}
        <rect x="10" y="170" width="120" height="50" rx="8" fill="#dbeafe" stroke="#3b82f6" />
        <text x="70" y="192" textAnchor="middle" fontSize="11" fontWeight="bold" fill="#3b82f6">Literature</text>
        <text x="70" y="207" textAnchor="middle" fontSize="10" fill="#888">(CPA Expert)</text>

        {/* Theory Agent */}
        <rect x="140" y="170" width="120" height="50" rx="8" fill="#d1fae5" stroke="#10b981" />
        <text x="200" y="192" textAnchor="middle" fontSize="11" fontWeight="bold" fill="#10b981">Theory</text>
        <text x="200" y="207" textAnchor="middle" fontSize="10" fill="#888">(Positioning)</text>

        {/* Polymathis Agent */}
        <rect x="270" y="170" width="120" height="50" rx="8" fill="#ede9fe" stroke="#8b5cf6" />
        <text x="330" y="192" textAnchor="middle" fontSize="11" fontWeight="bold" fill="#8b5cf6">Polymathis</text>
        <text x="330" y="207" textAnchor="middle" fontSize="10" fill="#888">(Cross-disciplinary)</text>

        {/* RAG stores */}
        <rect x="20" y="245" width="100" height="30" rx="6" fill="#f8fafc" stroke="#94a3b8" strokeDasharray="3" />
        <text x="70" y="264" textAnchor="middle" fontSize="9" fill="#64748b">CPA VectorStore</text>

        <rect x="150" y="245" width="100" height="30" rx="6" fill="#f8fafc" stroke="#94a3b8" strokeDasharray="3" />
        <text x="200" y="264" textAnchor="middle" fontSize="9" fill="#64748b">Theory VectorStore</text>

        <line x1="70" y1="220" x2="70" y2="245" stroke="#94a3b8" strokeWidth="1" strokeDasharray="3" />
        <line x1="200" y1="220" x2="200" y2="245" stroke="#94a3b8" strokeWidth="1" strokeDasharray="3" />

        {/* Arrow marker */}
        <defs>
          <marker id="arrow" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="#ccc" />
          </marker>
        </defs>
      </svg>
    </div>
  )
}

const styles = {
  container: { padding: '8px' },
}
