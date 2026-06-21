import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { fetchAllProducts } from '../api/client'
import { useAdmin } from '../context/AdminContext'
import styles from './AdminProducts.module.css'

export default function AdminProducts() {
  const { isAdmin, token, logout } = useAdmin()
  const navigate = useNavigate()
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  useEffect(() => {
    if (!isAdmin) { navigate('/admin/login'); return }
    fetchAllProducts(token)
      .then(p => setProducts([...p].sort((a, b) => a.id.localeCompare(b.id))))
      .finally(() => setLoading(false))
  }, [isAdmin])

  function handleLogout() {
    logout()
    navigate('/admin/login')
  }

  const visible = filter
    ? products.filter(p =>
        p.name.toLowerCase().includes(filter.toLowerCase()) ||
        p.category.toLowerCase().includes(filter.toLowerCase()) ||
        p.id.includes(filter)
      )
    : products

  return (
    <div className={styles.page}>
      <div className={styles.topbar}>
        <h1 className={styles.title}>Products</h1>
        <div className={styles.topbarRight}>
          <Link to="/" className={styles.navLink}>← Shop</Link>
          <button onClick={handleLogout} className={styles.logoutBtn}>Log out</button>
        </div>
      </div>

      <div className={styles.toolbar}>
        <input
          className={styles.search}
          placeholder="Filter by name, category or ID…"
          value={filter}
          onChange={e => setFilter(e.target.value)}
        />
        <span className={styles.count}>{visible.length} products</span>
      </div>

      {loading ? (
        <p className={styles.msg}>Loading…</p>
      ) : (
        <table className={styles.table}>
          <thead>
            <tr>
              <th></th>
              <th>ID</th>
              <th>Name</th>
              <th>Category</th>
              <th>Price</th>
              <th>Status</th>
              <th>Stock</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {visible.map(p => (
              <tr key={p.id} className={p.status !== 'for sale' ? styles.soldRow : !p.in_stock ? styles.outOfStock : ''}>
                <td className={styles.thumbCell}>
                  {p.images?.[0]
                    ? <img src={p.images[0]} alt="" className={styles.thumb} />
                    : <span className={styles.thumbEmoji}>{p.emoji}</span>
                  }
                </td>
                <td className={styles.idCell}>{p.id}</td>
                <td className={styles.nameCell}>{p.name}</td>
                <td>{p.category}</td>
                <td>${Number(p.price).toFixed(2)}</td>
                <td>
                  <span className={p.status === 'for sale' ? styles.statusForSale : styles.statusSold}>
                    {p.status ?? 'for sale'}
                  </span>
                </td>
                <td className={p.in_stock ? styles.inStock : styles.noStock}>
                  {p.in_stock ? 'In stock' : 'Out'}
                </td>
                <td>
                  <Link to={`/admin/product/${p.id}`} className={styles.editBtn}>
                    Edit
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
