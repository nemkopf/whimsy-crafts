import styles from './Footer.module.css'

function Footer() {
  return (
    <footer className={styles.footer}>
      <p>© {new Date().getFullYear()} Whimsy Crafts. Made with ❤️ by our family.</p>
    </footer>
  )
}

export default Footer
