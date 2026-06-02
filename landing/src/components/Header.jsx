import styles from './Header.module.css'

function Header() {
  return (
    <header className={styles.header}>
      <p className={styles.eyebrow}>✦ Handmade with love ✦</p>
      <h1 className={styles.title}>Whimsy Crafts</h1>
      <p className={styles.tagline}>Crafted by our family, made for yours</p>
      <div className={styles.wave}>
        <svg viewBox="0 0 1200 60" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M0,30 C300,60 900,0 1200,30 L1200,60 L0,60 Z" fill="#ffffff" />
        </svg>
      </div>
    </header>
  )
}

export default Header
