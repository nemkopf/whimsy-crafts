import { useState, useEffect, useRef } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchProduct } from '../api/client'
import { track } from '../analytics'
import { useCart } from '../context/CartContext'
import { useAdmin } from '../context/AdminContext'
import ContactModal from '../components/ContactModal'
import styles from './ProductPage.module.css'

// ── Zoomable image: scroll to zoom, drag to pan, double-click to reset ──
const CLICK_ZOOM = 2.5

function ZoomableImage({ src, alt }) {
  const containerRef = useRef(null)
  const transformRef = useRef({ scale: 1, x: 0, y: 0 })
  const [transform, setTransform] = useState({ scale: 1, x: 0, y: 0 })
  const [isDragging, setIsDragging] = useState(false)
  const dragOrigin = useRef({ x: 0, y: 0 })
  const pressOrigin = useRef({ x: 0, y: 0 })

  // Reset when photo changes
  useEffect(() => {
    const t = { scale: 1, x: 0, y: 0 }
    transformRef.current = t
    setTransform(t)
    setIsDragging(false)
  }, [src])

  // Non-passive wheel listener (passive:true blocks preventDefault)
  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    function onWheel(e) {
      e.preventDefault()
      const rect = el.getBoundingClientRect()
      const mx = e.clientX - rect.left
      const my = e.clientY - rect.top
      const prev = transformRef.current
      const factor = e.deltaY < 0 ? 1.18 : 1 / 1.18
      const newScale = Math.max(1, Math.min(7, prev.scale * factor))
      if (prev.scale === 1 && newScale > 1) track('photo_zoom', { by: 'wheel' })
      const ratio = newScale / prev.scale
      const newX = newScale === 1 ? 0 : mx - ratio * (mx - prev.x)
      const newY = newScale === 1 ? 0 : my - ratio * (my - prev.y)
      const next = { scale: newScale, x: newX, y: newY }
      transformRef.current = next
      setTransform(next)
    }
    el.addEventListener('wheel', onWheel, { passive: false })
    return () => el.removeEventListener('wheel', onWheel)
  }, [])

  function onMouseDown(e) {
    pressOrigin.current = { x: e.clientX, y: e.clientY }
    if (transformRef.current.scale <= 1) return
    e.preventDefault()
    setIsDragging(true)
    dragOrigin.current = {
      x: e.clientX - transformRef.current.x,
      y: e.clientY - transformRef.current.y,
    }
  }

  function onMouseMove(e) {
    if (!isDragging) return
    const next = {
      ...transformRef.current,
      x: e.clientX - dragOrigin.current.x,
      y: e.clientY - dragOrigin.current.y,
    }
    transformRef.current = next
    setTransform(next)
  }

  function onMouseUp() { setIsDragging(false) }

  // Click (or tap) zooms in on that spot; clicking a zoomed photo zooms back out.
  // A press that moved is a drag to pan, not a click.
  function onClick(e) {
    const moved = Math.hypot(e.clientX - pressOrigin.current.x, e.clientY - pressOrigin.current.y)
    if (moved > 5) return
    let t = { scale: 1, x: 0, y: 0 }
    if (transformRef.current.scale <= 1) {
      const rect = containerRef.current.getBoundingClientRect()
      const mx = e.clientX - rect.left
      const my = e.clientY - rect.top
      t = { scale: CLICK_ZOOM, x: mx - CLICK_ZOOM * mx, y: my - CLICK_ZOOM * my }
      track('photo_zoom', { by: 'click' })
    }
    transformRef.current = t
    setTransform(t)
    setIsDragging(false)
  }

  const isZoomed = transform.scale > 1

  return (
    <div
      ref={containerRef}
      className={styles.mainImage}
      onMouseDown={onMouseDown}
      onMouseMove={onMouseMove}
      onMouseUp={onMouseUp}
      onMouseLeave={onMouseUp}
      onClick={onClick}
      style={{ cursor: isZoomed ? (isDragging ? 'grabbing' : 'zoom-out') : 'zoom-in' }}
    >
      <img
        src={src}
        alt={alt}
        className={styles.img}
        draggable={false}
        style={{
          transform: `translate(${transform.x}px, ${transform.y}px) scale(${transform.scale})`,
          transformOrigin: '0 0',
          transition: isDragging ? 'none' : 'transform 0.12s ease-out',
          userSelect: 'none',
          pointerEvents: 'none',
        }}
      />
      <span className={styles.zoomHint}>
        {isZoomed ? 'click to zoom out · drag to move' : 'click or scroll to zoom'}
      </span>
    </div>
  )
}

/** Render a stored description string as structured HTML.
 *
 * Descriptions are stored with:
 *   \n   = line break within a paragraph / list item
 *   \n\n = section break (blank line between sections)
 *
 * The first line of each section after the opening block is treated as a
 * section header if it is short (<55 chars) and the block has more than one line.
 */
function Description({ text }) {
  if (!text) return null
  const blocks = text.split('\n\n').filter(b => b.trim())
  return (
    <div className={styles.description}>
      {blocks.map((block, bi) => {
        const lines = block.split('\n')
        const first = lines[0]
        // Section header: first line of a non-opening block that is short
        // and the block contains body text after it
        const isSection = bi > 0 && first.length < 55 && lines.length > 1
        const bodyLines = isSection ? lines.slice(1) : lines
        return (
          <div key={bi} className={styles.descBlock}>
            {isSection && <p className={styles.descHeader}>{first}</p>}
            <p className={styles.descPara}>{bodyLines.join('\n')}</p>
          </div>
        )
      })}
    </div>
  )
}

function ProductPage() {
  const { id } = useParams()
  const { addItem } = useCart()
  const { isAdmin } = useAdmin()

  const [product, setProduct] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedSize, setSelectedSize] = useState(null)
  const [selectedColor, setSelectedColor] = useState(null)
  const [added, setAdded] = useState(false)
  const [activeImage, setActiveImage] = useState(0)
  const [showContact, setShowContact] = useState(false)

  useEffect(() => {
    // Reset selections when navigating between products
    setLoading(true)
    setError(null)
    setSelectedSize(null)
    setSelectedColor(null)
    setActiveImage(0)

    fetchProduct(id)
      .then(data => {
        setProduct(data)
        track('product_view', { id: data.id, name: data.name, category: data.category, price: Number(data.price), photos: data.images?.length ?? 0 })
        setSelectedSize(data.sizes?.[0] ?? null)
        // Only pre-select color when there is exactly one option;
        // if multiple options exist the user must choose consciously
        setSelectedColor(data.colors?.length === 1 ? data.colors[0] : null)
      })
      .catch(err => {
        console.error(err)
        setError(err.message)
        track('product_load_failed', { id, error: String(err.message) })
      })
      .finally(() => setLoading(false))
  }, [id])

  function handleColorSelect(color) {
    setSelectedColor(color)
    track('select_color', { id: product?.id, color })
    // Switch to the mapped gallery photo for this color (if one is defined)
    const mapped = product?.color_images?.[color]
    if (mapped !== undefined) setActiveImage(mapped)
  }

  function handleAddToCart() {
    if (!canAdd) return
    addItem({
      id: product.id,
      name: product.name,
      price: product.price,
      emoji: product.emoji,
      image: product.images?.[0] ?? null,
      size: selectedSize,
      color: selectedColor ?? '',
    })
    track('add_to_cart', { id: product.id, name: product.name, price: Number(product.price), size: selectedSize, color: selectedColor ?? '' })
    setAdded(true)
    setTimeout(() => setAdded(false), 2000)
  }

  // canAdd: size always required; color only required when the product has color options
  const canAdd = selectedSize && (!product?.colors?.length || selectedColor)

  if (loading) {
    return (
      <div className={styles.page}>
        <div className={styles.inner}>
          <div className={styles.topBar}>
            <Link to="/" className={styles.back}>← Back to shop</Link>
          </div>
          <p className={styles.message}>Loading…</p>
        </div>
      </div>
    )
  }

  if (error || !product) {
    return (
      <div className={styles.notFound}>
        <p>Product not found.</p>
        <Link to="/">← Back to shop</Link>
      </div>
    )
  }

  return (
    <div className={styles.page}>
      <div className={styles.inner}>
        <div className={styles.topBar}>
          <Link to="/" className={styles.back}>← Back to shop</Link>
          {isAdmin && (
            <Link to={`/admin/product/${id}`} className={styles.editLink}>
              ✎ Edit listing
            </Link>
          )}
        </div>

        <div className={styles.layout}>
          <div className={styles.imagePanel}>
            <div className={styles.mainImageWrap}>
              {product.images && product.images.length > 0
                ? <ZoomableImage
                    src={product.images[activeImage]}
                    alt={product.name}
                  />
                : <div className={styles.mainImage}>
                    <span className={styles.emoji}>{product.emoji}</span>
                  </div>
              }
            </div>
            {product.images && product.images.length > 1 && (
              <div className={styles.thumbnails}>
                {product.images.map((src, i) => (
                  <button
                    key={i}
                    className={`${styles.thumb} ${i === activeImage ? styles.thumbActive : ''}`}
                    onClick={() => setActiveImage(i)}
                  >
                    <img src={src} alt={`${product.name} view ${i + 1}`} />
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className={styles.info}>
            <p className={styles.category}>{product.category}</p>
            <h1 className={styles.name}>{product.name}</h1>
            <p className={styles.price}>${Number(product.price).toFixed(2)}</p>

            <Description text={product.description} />

            {product.details && Object.keys(product.details).length > 0 && (
              <table className={styles.details}>
                <tbody>
                  {Object.entries(product.details).map(([label, value]) => (
                    <tr key={label}>
                      <th>{label}</th>
                      <td>{value}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            <div className={styles.options}>
              <div className={styles.optionGroup}>
                <p className={styles.optionLabel}>Size</p>
                <div className={styles.optionButtons}>
                  {product.sizes.map(size => (
                    <button
                      key={size}
                      className={`${styles.optionBtn} ${selectedSize === size ? styles.optionBtnActive : ''}`}
                      onClick={() => setSelectedSize(size)}
                    >
                      {size}
                    </button>
                  ))}
                </div>
              </div>

              <div className={styles.optionGroup}>
                <p className={styles.optionLabel}>Color</p>
                <div className={styles.optionButtons}>
                  {product.colors.map(color => (
                    <button
                      key={color}
                      className={`${styles.optionBtn} ${selectedColor === color ? styles.optionBtnActive : ''}`}
                      onClick={() => handleColorSelect(color)}
                    >
                      {color}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <button
              className={`${styles.addBtn} ${!canAdd ? styles.addBtnDisabled : ''} ${added ? styles.addBtnAdded : ''}`}
              onClick={handleAddToCart}
              disabled={!canAdd}
            >
              {added ? '✓ Added to cart!' : 'Add to cart'}
            </button>

            {!canAdd && product && (
              <p className={styles.hint}>Please select a size{product.colors?.length > 0 ? ' and color' : ''}</p>
            )}

            <button
              className={styles.contactBtn}
              onClick={() => setShowContact(true)}
            >
              💬 Message seller
            </button>
          </div>
        </div>
      </div>

      {showContact && (
        <ContactModal
          product={product}
          onClose={() => setShowContact(false)}
        />
      )}
    </div>
  )
}

export default ProductPage
