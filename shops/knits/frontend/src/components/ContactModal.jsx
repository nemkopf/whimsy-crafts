import { useState, useEffect } from 'react'
import { sendContactMessage } from '../api/client'
import { track } from '../analytics'
import styles from './ContactModal.module.css'

export default function ContactModal({ product, onClose }) {
  const [name,    setName]    = useState('')
  const [email,   setEmail]   = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [sent,    setSent]    = useState(false)
  const [error,   setError]   = useState('')

  // Close on Escape
  useEffect(() => {
    function onKey(e) { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  async function handleSubmit(e) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await sendContactMessage({
        product_id:     product.id,
        product_name:   product.name,
        customer_name:  name,
        customer_email: email,
        message,
      })
      setSent(true)
      track('contact_sent')
    } catch (err) {
      track('contact_failed', { error: String(err.message) })
      setError(err.message || 'Something went wrong. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.modal} onClick={e => e.stopPropagation()}>

        {/* Header */}
        <div className={styles.header}>
          <div className={styles.seller}>
            <div className={styles.avatar}>🧶</div>
            <span className={styles.sellerName}>Whimsy Crafts</span>
          </div>
          <button className={styles.close} onClick={onClose} aria-label="Close">✕</button>
        </div>

        {/* Product row */}
        <div className={styles.productRow}>
          <div className={styles.productThumb}>
            {product.images?.[0]
              ? <img src={product.images[0]} alt={product.name} />
              : <span>{product.emoji}</span>}
          </div>
          <p className={styles.productName}>{product.name}</p>
        </div>

        {sent ? (
          <div className={styles.success}>
            <p className={styles.successIcon}>✓</p>
            <p className={styles.successText}>Message sent!</p>
            <p className={styles.successSub}>We'll reply to {email} as soon as possible.</p>
            <button className={styles.doneBtn} onClick={onClose}>Done</button>
          </div>
        ) : (
          <form className={styles.form} onSubmit={handleSubmit}>
            <input
              className={styles.input}
              type="text"
              placeholder="Your name (optional)"
              value={name}
              onChange={e => setName(e.target.value)}
            />
            <input
              className={styles.input}
              type="email"
              placeholder="Your email *"
              required
              value={email}
              onChange={e => setEmail(e.target.value)}
            />
            <textarea
              className={styles.textarea}
              placeholder="Write your message…"
              required
              rows={5}
              value={message}
              onChange={e => setMessage(e.target.value)}
            />
            {error && <p className={styles.error}>{error}</p>}
            <button
              className={styles.submitBtn}
              type="submit"
              disabled={loading}
            >
              {loading ? 'Sending…' : 'Send message'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
