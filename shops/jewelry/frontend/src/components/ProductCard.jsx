import { Link } from 'react-router-dom'
import styles from './ProductCard.module.css'

export default function ProductCard({ product }) {
  const thumb = product.images?.[0]

  return (
    <Link to={`/product/${product.id}`} className={styles.card}>
      <div className={styles.image}>
        {thumb
          ? <img src={thumb} alt={product.name} className={styles.img} />
          : <span className={styles.emoji}>{product.emoji || '💎'}</span>
        }
      </div>
      <div className={styles.info}>
        <p className={styles.category}>{product.category}</p>
        <h3 className={styles.name}>{product.name}</h3>
        <p className={styles.price}>${Number(product.price).toFixed(2)}</p>
      </div>
    </Link>
  )
}
