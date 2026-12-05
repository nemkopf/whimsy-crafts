import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useCart } from '../context/CartContext'
import { track } from '../analytics'
import styles from './OrderSuccess.module.css'

export default function OrderSuccess() {
  const { clearCart } = useCart()

  // Clear the cart once on mount (payment completed)
  useEffect(() => {
    track('order_complete')
    clearCart()
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className={styles.page}>
      <div className={styles.card}>
        <div className={styles.checkmark}>✓</div>
        <h1 className={styles.title}>Thank you for your order!</h1>
        <p className={styles.text}>
          Your payment was successful. You'll receive a confirmation email from Stripe shortly.
        </p>
        <p className={styles.text}>
          Your handknitted items will be lovingly packed and on their way to you.
          Shipping within the US takes 5–10 business days.
        </p>
        <p className={styles.text}>
          Questions? Reply to your Stripe receipt email or reach out anytime.
        </p>
        <Link to="/" className={styles.btn}>Continue shopping</Link>
      </div>
    </div>
  )
}
