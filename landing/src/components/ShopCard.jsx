import styles from './ShopCard.module.css'

function ShopCard({ shop }) {
  const v = shop.variant // 'knits' | 'jewelry'
  return (
    <a
      href={shop.available ? shop.url : undefined}
      className={`${styles.card} ${styles[v]}`}
      aria-disabled={!shop.available}
    >
      <div className={styles.cardHeader}>
        <span className={styles.icon}>{shop.icon}</span>
        <h2 className={styles.name}>{shop.title}</h2>
        <p className={styles.subtitle}>{shop.subtitle}</p>
      </div>
      <div className={styles.cardBody}>
        <p className={styles.description}>{shop.description}</p>
        <div className={styles.tags}>
          {shop.tags.map(t => <span key={t} className={styles.tag}>{t}</span>)}
        </div>
        {shop.available
          ? <span className={styles.link}>Visit shop →</span>
          : <span className={styles.comingSoon}>Coming soon</span>
        }
      </div>
    </a>
  )
}

export default ShopCard
