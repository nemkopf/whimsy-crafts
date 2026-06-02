import styles from './ShopCard.module.css'

function ShopCard({ shop }) {
  return (
    <div className={styles.card}>
      <div className={styles.icon}>{shop.icon}</div>
      <h2 className={styles.name}>{shop.name}</h2>
      <p className={styles.description}>{shop.description}</p>
      {shop.available ? (
        <a href={shop.url} className={styles.link}>Visit shop →</a>
      ) : (
        <span className={styles.comingSoon}>Coming soon</span>
      )}
    </div>
  )
}

export default ShopCard
