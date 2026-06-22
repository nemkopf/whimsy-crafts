import { Link } from 'react-router-dom'
import styles from './ProductCard.module.css'

function ProductCard({ product }) {
  return (
    <Link to={`/product/${product.id}`} className={styles.card}>
      <div className={styles.image}>
        {product.images && product.images.length > 0
          ? <img src={product.images[0]} alt={product.name} className={styles.img} />
          : <span className={styles.emoji}>{product.emoji}</span>
        }
      </div>
      <div className={styles.body}>
        <p className={styles.category}>{product.category}</p>
        <h3 className={styles.name}>{product.name}</h3>
        <p className={styles.price}>${Number(product.price).toFixed(2)}</p>
      </div>
    </Link>
  )
}

export default ProductCard
