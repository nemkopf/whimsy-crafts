import styles from './Header.module.css'

function Header() {
  return (
    <header className={styles.header}>
      <p className={styles.eyebrow}>✦ Handmade with love ✦</p>
      <h1 className={styles.title}>Whimsy Crafts</h1>
      <p className={styles.tagline}>Two small shops, made by hand. Each piece is one of a kind — created with care, shipped with joy.</p>
      <div className={styles.wave}>
        <svg viewBox="0 0 1200 60" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M0,30 C300,60 900,0 1200,30 L1200,60 L0,60 Z" fill="#faf8f5" />
        </svg>
      </div>
    </header>
  )
}

export default Header
