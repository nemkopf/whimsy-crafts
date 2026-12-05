import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useCart } from '../context/CartContext'
import { createCheckoutSession } from '../api/client'
import { track } from '../analytics'
import styles from './CartPage.module.css'

function CartPage() {
  const { cart, removeItem, updateQuantity, totalPrice } = useCart()
  const [checkoutLoading, setCheckoutLoading] = useState(false)
  const [checkoutError, setCheckoutError]     = useState('')

  const FREE_SHIPPING_THRESHOLD = 75
  const shippingCost = totalPrice >= FREE_SHIPPING_THRESHOLD ? 0 : 6
  const orderTotal   = totalPrice + shippingCost

  async function handleCheckout() {
    setCheckoutLoading(true)
    setCheckoutError('')
    track('checkout_start', {
      items: cart.map(i => ({ id: i.id, qty: i.quantity, price: Number(i.price) })),
      subtotal: totalPrice,
      shipping: shippingCost,
    })
    try {
      const { url } = await createCheckoutSession(cart)
      window.location.href = url
    } catch (err) {
      track('checkout_failed', { error: String(err.message) })
      setCheckoutError(err.message)
      setCheckoutLoading(false)
    }
  }

  if (cart.length === 0) {
    return (
      <div className={styles.empty}>
        <p className={styles.emptyEmoji}>🧶</p>
        <h2 className={styles.emptyTitle}>Your cart is empty</h2>
        <p className={styles.emptyText}>Head back to the shop to find something you'll love.</p>
        <Link to="/" className={styles.shopLink}>Browse the shop</Link>
      </div>
    )
  }

  return (
    <div className={styles.page}>
      <div className={styles.inner}>
        <h1 className={styles.title}>Your Cart</h1>

        <div className={styles.layout}>
          <div className={styles.items}>
            {cart.map((item, index) => (
              <div key={index} className={styles.item}>
                <div className={styles.itemEmoji}>
                  {item.image
                    ? <img src={item.image} alt={item.name} className={styles.itemThumb} />
                    : item.emoji}
                </div>
                <div className={styles.itemDetails}>
                  <h3 className={styles.itemName}>{item.name}</h3>
                  <p className={styles.itemMeta}>{item.size} · {item.color}</p>
                  <p className={styles.itemPrice}>${Number(item.price).toFixed(2)}</p>
                </div>
                <div className={styles.itemControls}>
                  <div className={styles.quantity}>
                    <button
                      className={styles.qtyBtn}
                      onClick={() => updateQuantity(index, item.quantity - 1)}
                    >−</button>
                    <span className={styles.qtyValue}>{item.quantity}</span>
                    <button
                      className={styles.qtyBtn}
                      onClick={() => updateQuantity(index, item.quantity + 1)}
                    >+</button>
                  </div>
                  <button
                    className={styles.removeBtn}
                    onClick={() => removeItem(index)}
                  >
                    Remove
                  </button>
                </div>
              </div>
            ))}
          </div>

          <div className={styles.summary}>
            <h2 className={styles.summaryTitle}>Order Summary</h2>
            <div className={styles.summaryRow}>
              <span>Subtotal</span>
              <span>${totalPrice.toFixed(2)}</span>
            </div>
            <div className={styles.summaryRow}>
              <span>Shipping</span>
              <span className={shippingCost === 0 ? styles.shippingFree : styles.shipping}>
                {shippingCost === 0 ? 'Free 🎉' : `$${shippingCost.toFixed(2)}`}
              </span>
            </div>
            {totalPrice < FREE_SHIPPING_THRESHOLD && (
              <p className={styles.freeShippingNudge}>
                Add ${(FREE_SHIPPING_THRESHOLD - totalPrice).toFixed(2)} more for free shipping
              </p>
            )}
            <div className={`${styles.summaryRow} ${styles.total}`}>
              <span>Total</span>
              <span>${orderTotal.toFixed(2)}</span>
            </div>
            {checkoutError && (
              <p className={styles.checkoutError}>{checkoutError}</p>
            )}
            <button
              className={styles.checkoutBtn}
              onClick={handleCheckout}
              disabled={checkoutLoading}
            >
              {checkoutLoading ? 'Redirecting…' : 'Proceed to checkout'}
            </button>
            <Link to="/" className={styles.continueLink}>← Continue shopping</Link>
          </div>
        </div>
      </div>
    </div>
  )
}

export default CartPage
