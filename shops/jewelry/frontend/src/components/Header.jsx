import { Link } from 'react-router-dom'
import { useCart } from '../context/CartContext'
import styles from './Header.module.css'

export default function Header() {
  const { totalItems } = useCart()

  return (
    <header className={styles.header}>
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
