import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAdmin } from '../context/AdminContext'
import { pingAdmin } from '../api/client'
import styles from './AdminLogin.module.css'

export default function AdminLogin() {
  const { isAdmin, login } = useAdmin()
  const navigate = useNavigate()
  const [token, setToken] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  // Already logged in — go straight to dashboard
  if (isAdmin) {
    navigate('/admin/products')
    return null
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!token.trim()) return
    setLoading(true)
    setError('')
    const ok = await pingAdmin(token.trim())
    setLoading(false)
    if (ok) {
      login(token.trim())
      navigate('/admin/products')
    } else {
      setError('Invalid admin token.')
    }
  }

  return (
    <div className={styles.page}>
      <form onSubmit={handleSubmit} className={styles.form}>
        <h1 className={styles.title}>Admin</h1>
        <label className={styles.label}>
          Token
          <input
            type="password"
            className={styles.input}
            value={token}
            onChange={e => setToken(e.target.value)}
            autoFocus
            autoComplete="current-password"
          />
        </label>
        {error && <p className={styles.error}>{error}</p>}
        <button type="submit" className={styles.btn} disabled={loading}>
          {loading ? 'Checking…' : 'Sign in'}
        </button>
        <Link to="/" className={styles.shopLink}>← Back to shop</Link>
      </form>
    </div>
  )
}
