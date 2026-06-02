import styles from './Contact.module.css'

function Contact() {
    return (
        <section className={styles.contact}>
            <h2 className={styles.title}>Get in Touch</h2>
            <p className={styles.text}>
                Questions, custom orders, or just want to say hello?
            </p>
            <a href="mailto:nemkopf@gmail.com" className={styles.email}>
                nemkopf@gmail.com
            </a>
        </section>
    )
}

export default Contact