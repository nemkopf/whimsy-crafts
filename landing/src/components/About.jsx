import styles from './About.module.css'

function About() {
  return (
    <section className={styles.about}>
      <div className={styles.inner}>
        <h2 className={styles.title}>About Us</h2>
        <div className={styles.divider} />
        <p className={styles.text}>
          We are a family of makers. Everything in our shops is handcrafted
          by us — knitted, sewn, or built with care. No mass production,
          no shortcuts. Just things made slowly, with love.
        </p>
      </div>
    </section>
  )
}

export default About
