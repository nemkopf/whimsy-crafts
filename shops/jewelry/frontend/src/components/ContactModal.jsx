import { useState, useEffect, useRef } from 'react'
import { sendContactMessage } from '../api/client'
import { track } from '../analytics'
import styles from './ContactModal.module.css'

export default function ContactModal({ product, onClose }) {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [message, setMessage] = useState('')
  const [sending, setSending] = useState(false)
  const [sent, setSent] = useState(false)
  const [error, setError] = useState('')
  const overlayRef = useRef(null)

  useEffect(() => {
    function handleKey(e) {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', handleKey)
    return () => document.removeEventListener('keydown', handleKey)
  }, [onClose])

  async function handleSubmit(e) {
    e.preventDefault()
    if (!email.trim() || !message.trim()) return
    setSending(true)
    setError('')
    try {
      await sendContactMessage({
        product_id: product.id,
        product_name: product.name,
        customer_name: name,
        customer_email: email,
        message,
      })
      setSent(true)
      track('contact_sent')
    } catch (err) {
      track('contact_failed', { error: String(err.message) })
      setError(err.message || 'Could not send message. Please try again.')
    } finally {
      setSending(false)
    }
  }

  const thumb = product.images?.[0]

  return (
    <div
      className={styles.overlay}
      ref={overlayRef}
      onClick={e => { if (e.target === overlayRef.current) onClose() }}
    >
      <div className={styles.modal}>
        <button className={styles.close} onClick={onClose} aria-label="Close">✕</button>

        {/* Seller header */}
        <div className={styles.seller}>
          <div className={styles.sellerAvatar}>💎</div>
          <div>
            <p className={styles.sellerName}>Whimsy Jewels</p>
            <p className={styles.sellerSub}>Handcrafted gemstone jewelry</p>
          </div>
        </div>

        {/* Product row */}
        <div className={styles.productRow}>
          <div className={styles.productThumb}>
            {thumb
              ? <img src={thumb} alt={product.name} className={styles.thumbImg} />
              : <span>{product.emoji || '💎'}</span>
            }
          </div>
          <p className={styles.productName}>{product.name}</p>
        </div>

        {sent ? (
          <div className={styles.success}>
            <p className={styles.successIcon}>✉️</p>
            <p className={styles.successText}>Your message was sent! The seller will reply to your email.</p>
            <button className={styles.doneBtn} onClick={onClose}>Done</button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className={styles.form}>
            <label className={styles.label}>
              Your name <span className={styles.optional}>(optional)</span>
              <input
                className={styles.input}
                type="text"
                value={name}
                onChange={e => setName(e.target.value)}
                placeholder="Jane Smith"
              />
            </label>

            <label className={styles.label}>
              Your email <span className={styles.required}>*</span>
              <input
                className={styles.input}
                type="email"
                required
                value={email}
                onChange={e => setEmail(e.target.value)}
                placeholder="you@example.com"
              />
            </label>

            <label className={styles.label}>
              Message <span className={styles.required}>*</span>
              <textarea
                className={styles.textarea}
                required
                value={message}
                onChange={e => setMessage(e.target.value)}
                placeholder="Ask about size, customisation, shipping…"
                rows={4}
              />
            </label>

            {error && <p className={styles.error}>{error}</p>}

            <button
              type="submit"
              className={styles.sendBtn}
              disabled={sending || !email.trim() || !message.trim()}
            >
              {sending ? 'Sending…' : 'Send message'}
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
