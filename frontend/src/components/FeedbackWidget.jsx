import React, { useState } from 'react'

export default function FeedbackWidget({ qaId, token }) {
  const [rating, setRating] = useState(null)
  const [comment, setComment] = useState('')
  const [showComment, setShowComment] = useState(false)
  const [submitted, setSubmitted] = useState(false)

  const submitFeedback = async (selectedRating) => {
    setRating(selectedRating)
    try {
      await fetch('/api/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          qa_log_id: qaId,
          rating: selectedRating,
          comment,
        }),
      })
      if (selectedRating >= 3) {
        setShowComment(true)
      } else {
        setSubmitted(true)
      }
    } catch (err) {
      console.error('Feedback error:', err)
    }
  }

  const submitComment = async () => {
    try {
      await fetch('/api/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          qa_log_id: qaId,
          rating: rating,
          comment,
        }),
      })
      setSubmitted(true)
    } catch (err) {
      console.error('Feedback error:', err)
    }
  }

  if (submitted) {
    return <div style={styles.thanks}>Thanks for your feedback!</div>
  }

  return (
    <div style={styles.container}>
      {!rating && (
        <div style={styles.buttons}>
          <button onClick={() => submitFeedback(1)} style={styles.btn} title="Not helpful">
            &#x1F44E;
          </button>
          <button onClick={() => submitFeedback(2)} style={styles.btn} title="Neutral">
            &#x2796;
          </button>
          <button onClick={() => submitFeedback(3)} style={styles.btn} title="Helpful">
            &#x1F44D;
          </button>
        </div>
      )}

      {showComment && (
        <div style={styles.commentBox}>
          <input
            type="text"
            placeholder="What was most useful? (optional)"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            style={styles.commentInput}
          />
          <button onClick={submitComment} style={styles.submitBtn}>Save</button>
        </div>
      )}
    </div>
  )
}

const styles = {
  container: { marginTop: '8px', paddingTop: '8px', borderTop: '1px solid #eee' },
  buttons: { display: 'flex', gap: '8px' },
  btn: {
    background: 'none', border: '1px solid #ddd', borderRadius: '4px',
    padding: '4px 8px', cursor: 'pointer', fontSize: '16px',
  },
  thanks: { fontSize: '12px', color: '#10b981', fontStyle: 'italic' },
  commentBox: { display: 'flex', gap: '8px', marginTop: '8px' },
  commentInput: {
    flex: 1, padding: '6px 10px', border: '1px solid #ddd', borderRadius: '4px',
    fontSize: '13px', outline: 'none',
  },
  submitBtn: {
    padding: '6px 12px', background: '#10b981', color: '#fff',
    border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '12px',
  },
}
