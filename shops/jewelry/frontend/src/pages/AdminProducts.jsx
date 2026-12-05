import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { fetchAllProducts } from '../api/client'
import { useAdmin } from '../context/AdminContext'
import styles from './AdminProducts.module.css'

// Fields copied by Clone — photos are deliberately left out (removing a photo deletes the S3 file)
const CLONE_FIELDS = ['category', 'price', 'description', 'sizes', 'colors', 'in_stock', 'emoji', 'details']

export default function AdminProducts() {
  const { isAdmin, token, logout } = useAdmin()
  const navigate = useNavigate()
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')
  const [selectedId, setSelectedId] = useState(null)

  useEffect(() => {
    if (!isAdmin) { navigate('/admin/login'); return }
    fetchAllProducts(token)
      .then(p => setProducts([...p].sort((a, b) => a.id.localeCompare(b.id))))
      .finally(() => setLoading(false))
  }, [isAdmin])

  // New and Clone only open the form — nothing is saved until Create is clicked there
  function handleNewProduct() {
    navigate('/admin/product/new')
  }

  function handleClone() {
    const data = Object.fromEntries(CLONE_FIELDS.filter(f => selected[f] !== undefined).map(f => [f, selected[f]]))
    navigate('/admin/product/new', {
      state: { clone: { ...data, name: `Copy of ${selected.name}`, price: Number(selected.price) || 0 } },
    })
  }

  function handleEdit() {
    navigate(`/admin/product/${selected.id}`)
  }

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

  // A selection hidden by the filter doesn't count — Edit/Clone only act on what you can see
  const selected = visible.find(p => p.id === selectedId) ?? null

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
        <div className={styles.actions}>
          <button className={styles.newBtn} onClick={handleNewProduct}>+ New product</button>
          <button className={styles.actionBtn} onClick={handleEdit} disabled={!selected}>
            Edit
          </button>
          <button className={styles.actionBtn} onClick={handleClone} disabled={!selected}>
            Clone
          </button>
        </div>
      </div>

      {loading ? (
        <p className={styles.msg}>Loading…</p>
      ) : (
        <table className={styles.table}>
          <thead>
            <tr>
              <th className={styles.selectCell}></th>
              <th></th>
              <th>ID</th>
              <th>Name</th>
              <th>Category</th>
              <th>Price</th>
              <th>Status</th>
              <th>Stock</th>
            </tr>
          </thead>
          <tbody>
            {visible.map(p => (
              <tr
                key={p.id}
                onClick={() => setSelectedId(p.id)}
                onDoubleClick={() => navigate(`/admin/product/${p.id}`)}
                className={[
                  styles.row,
                  p.id === selected?.id ? styles.selectedRow : '',
                  p.status !== 'for sale' ? styles.soldRow : !p.in_stock ? styles.outOfStock : '',
                ].join(' ')}
              >
                <td className={styles.selectCell}>
                  <input
                    type="radio"
                    name="selectedProduct"
                    checked={p.id === selected?.id}
                    onChange={() => setSelectedId(p.id)}
                    aria-label={`Select ${p.name}`}
                  />
                </td>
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
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
