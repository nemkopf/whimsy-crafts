import { Link } from 'react-router-dom'
import { useCart } from '../context/CartContext'
import styles from './Header.module.css'

export default function Header() {
  const { totalItems } = useCart()

  return (
    <header className={styles.header}>
      {/* Keep in sync with SHIPPING_FLAT_CENTS / FREE_SHIPPING_CENTS in backend payments.py */}
      <div className={styles.shippingBar}>
        $6 flat-rate US shipping · <strong>Free shipping on orders $75+</strong>
      </div>
      <div className={styles.inner}>
        <Link to="/" className={styles.logo}>
          <span className={styles.logoGem}>💎</span>
          <span className={styles.logoText}>Whimsy Jewels</span>
        </Link>

        <nav className={styles.nav}>
          <a href="https://whimsy-crafts.com" className={styles.navLink}>All shops</a>
          <Link to="/cart" className={styles.cartLink}>
            <span className={styles.cartIcon}>🛍</span>
            {totalItems > 0 && (
              <span className={styles.cartBadge}>{totalItems}</span>
            )}
          </Link>
        </nav>
      </div>
    </header>
  )
}
