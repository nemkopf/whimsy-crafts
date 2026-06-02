import { Link } from 'react-router-dom'
import { useCart } from '../context/CartContext'
import styles from './CartPage.module.css'

function CartPage() {
  const { cart, removeItem, updateQuantity, totalPrice } = useCart()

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
                <div className={styles.itemEmoji}>{item.emoji}</div>
                <div className={styles.itemDetails}>
                  <h3 className={styles.itemName}>{item.name}</h3>
                  <p className={styles.itemMeta}>{item.size} · {item.color}</p>
                  <p className={styles.itemPrice}>${item.price}</p>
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
              <span className={styles.shipping}>Calculated at checkout</span>
            </div>
            <div className={`${styles.summaryRow} ${styles.total}`}>
              <span>Total</span>
              <span>${totalPrice.toFixed(2)}</span>
            </div>
            <button className={styles.checkoutBtn}>
              Proceed to checkout
            </button>
            <Link to="/" className={styles.continueLink}>← Continue shopping</Link>
          </div>
        </div>
      </div>
    </div>
  )
}

export default CartPage
