import React from 'react'

export default function ResearchCard({ title, davisType, assumption, vacantSpace, feasibility }) {
  return (
    <div style={styles.card}>
      <h4 style={styles.title}>{title}</h4>

      {davisType && (
        <div style={styles.tag}>
          <span style={styles.tagLabel}>Davis Type:</span> {davisType}
        </div>
      )}

      {assumption && (
        <div style={styles.section}>
          <span style={styles.sectionLabel}>B-level Assumption:</span>
          <p style={styles.text}>{assumption}</p>
        </div>
      )}

      {vacantSpace && (
        <div style={styles.section}>
          <span style={styles.sectionLabel}>Vacant Space:</span>
          <p style={styles.text}>{vacantSpace}</p>
        </div>
      )}

      {feasibility && (
        <div style={styles.section}>
          <span style={styles.sectionLabel}>Data Feasibility:</span>
          <p style={styles.text}>{feasibility}</p>
        </div>
      )}
    </div>
  )
}

const styles = {
  card: {
    background: '#fff', border: '1px solid #e5e7eb', borderRadius: '10px',
    padding: '16px', marginBottom: '12px',
    boxShadow: '0 1px 3px rgba(0,0,0,0.06)',
  },
  title: { fontSize: '15px', color: '#1a1a2e', marginBottom: '8px' },
  tag: {
    display: 'inline-block', background: '#fef3c7', padding: '3px 10px',
    borderRadius: '4px', fontSize: '12px', color: '#92400e', marginBottom: '10px',
  },
  tagLabel: { fontWeight: 'bold' },
  section: { marginBottom: '8px' },
  sectionLabel: { fontSize: '12px', fontWeight: 'bold', color: '#888' },
  text: { fontSize: '13px', color: '#555', marginTop: '2px', lineHeight: '1.5' },
}
