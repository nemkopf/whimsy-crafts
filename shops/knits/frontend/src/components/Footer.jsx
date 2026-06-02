import styles from './Footer.module.css'

function Footer() {
  return (
    <footer className={styles.footer}>
      <p>
        © {new Date().getFullYear()} Whimsy Knits · Part of{' '}
        <a href="https://whimsy-crafts.com" className={styles.link}>Whimsy Crafts</a>
      </p>
      <p className={styles.sub}>Handknitted with love 🧶</p>
    </footer>
  )
}

export default Footer
