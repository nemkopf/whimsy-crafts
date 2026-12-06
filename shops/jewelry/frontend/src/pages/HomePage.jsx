import { useState, useEffect } from 'react'
import ProductCard from '../components/ProductCard'
import { fetchProducts } from '../api/client'
import { track } from '../analytics'
import { matchesSearch } from '../search'
import styles from './HomePage.module.css'

// Featured products shown first, in this order
const PINNED = ['jew_006', 'jew_005', 'jew_007', 'jew_001']

function sortProducts(list) {
  return [...list].sort((a, b) => {
    const ai = PINNED.indexOf(a.id)
    const bi = PINNED.indexOf(b.id)
    if (ai !== -1 && bi !== -1) return ai - bi
    if (ai !== -1) return -1
    if (bi !== -1) return 1
    return a.id.localeCompare(b.id)
  })
}

function HomePage() {
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState(['All'])
  const [activeCategory, setActiveCategory] = useState('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [search, setSearch] = useState('')

  useEffect(() => {
    fetchProducts()
      .then(data => {
        setProducts(sortProducts(data))
        const unique = [...new Set(data.map(p => p.category))]
        const cats = unique.map(c => c.charAt(0).toUpperCase() + c.slice(1))
        setCategories(['All', ...cats])
      })
      .catch(err => {
        console.error(err)
        track('products_load_failed', { error: String(err.message) })
        setError("Couldn't load products. Please try again later.")
      })
      .finally(() => setLoading(false))
  }, [])

  // A new search looks across every category; picking a category afterwards narrows the results
  function handleSearch(value) {
    if (value.trim() && !search.trim()) setActiveCategory('All')
    setSearch(value)
  }

  function handleCategory(cat) {
    setActiveCategory(cat)
    track('category_select', { category: cat })
  }

  const filtered = products
    .filter(p => activeCategory === 'All' || p.category === activeCategory.toLowerCase())
    .filter(p => matchesSearch(p, search))

  // Record a search once the visitor stops typing, with how many items it found
  const resultCount = filtered.length
  useEffect(() => {
    const query = search.trim()
    if (!query) return
    const t = setTimeout(() => track('search', { query, results: resultCount, category: activeCategory }), 1200)
    return () => clearTimeout(t)
  }, [search, activeCategory, resultCount])

  return (
    <div className={styles.page}>
      <div className={styles.hero}>
        <p className={styles.eyebrow}>✦ Handcrafted with love ✦</p>
        <h1 className={styles.title}>Whimsy Jewels</h1>
        <p className={styles.subtitle}>Gemstone bracelets & earrings — one of a kind, made by hand</p>
      </div>

      <div className={styles.content}>
        {loading && <p className={styles.message}>Loading…</p>}
        {error && <p className={styles.error}>{error}</p>}

        {!loading && !error && (
          <>
            <div className={styles.searchBar}>
              <span className={styles.searchIcon}>🔍</span>
              <input
                className={styles.searchInput}
                type="search"
                placeholder="Search jewelry…"
                value={search}
                onChange={e => handleSearch(e.target.value)}
              />
              {search && (
                <button className={styles.searchClear} onClick={() => setSearch('')}>✕</button>
              )}
            </div>

            <div className={styles.filters}>
              {categories.map(cat => (
                <button
                  key={cat}
                  className={`${styles.filter} ${activeCategory === cat ? styles.filterActive : ''}`}
                  onClick={() => handleCategory(cat)}
                >
                  {cat}
                </button>
              ))}
            </div>

            <p className={styles.count}>
              {filtered.length} {filtered.length === 1 ? 'piece' : 'pieces'}
            </p>

            {filtered.length === 0 ? (
              <p className={styles.noResults}>No items found for "{search}".</p>
            ) : (
              <div className={styles.grid}>
                {filtered.map(product => (
                  <ProductCard key={product.id} product={product} />
                ))}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

export default HomePage
