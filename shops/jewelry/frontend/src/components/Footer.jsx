import styles from './Footer.module.css'

export default function Footer() {
  return (
    <footer className={styles.footer}>
      <div className={styles.inner}>
        <p className={styles.brand}>💎 Whimsy Jewels</p>
        <p className={styles.tagline}>Handcrafted gemstone jewelry, made with love</p>
        <p className={styles.copy}>© {new Date().getFullYear()} Whimsy Crafts. All rights reserved.</p>
      </div>
    </footer>
  )
}
