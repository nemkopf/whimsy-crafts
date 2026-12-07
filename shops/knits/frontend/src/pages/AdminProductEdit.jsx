import { useState, useEffect, useRef } from 'react'
import { useParams, Link, useNavigate, useLocation } from 'react-router-dom'
import { fetchAdminProduct, createProduct, updateProduct, uploadImage, removeImage, updateProductStatus } from '../api/client'
import { useAdmin } from '../context/AdminContext'
import styles from './AdminProductEdit.module.css'

const CATEGORIES = ['socks', 'hats', 'sweaters', 'toys', 'accessories']

const STATUSES = ['for sale', 'draft', 'sold', 'sold on ebay']

export default function AdminProductEdit() {
  const { id } = useParams()
  const location = useLocation()
  // /admin/product/new — nothing exists in the database until the admin clicks Create
  const isNew = id === 'new'
  const { token, isAdmin } = useAdmin()
  const navigate = useNavigate()

  const [product, setProduct] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [saveState, setSaveState] = useState(null) // null | 'saved' | 'error'
  const [errorMsg, setErrorMsg] = useState('')
  const [status, setStatus] = useState('for sale')
  const [imageUploading, setImageUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState('') // e.g. "2 of 5"
  const [imageError, setImageError] = useState('')
  const [removingIndex, setRemovingIndex] = useState(null) // index being removed
  const fileInputRef = useRef(null)
  const [pendingFiles, setPendingFiles] = useState([]) // new product: [{file, url}] uploaded on Create

  // Form state
  const [name, setName] = useState('')
  const [category, setCategory] = useState('socks')
  const [price, setPrice] = useState('')
  const [emoji, setEmoji] = useState('')
  const [inStock, setInStock] = useState(true)
  const [description, setDescription] = useState('')
  const [sizesText, setSizesText] = useState('')
  const [colorsText, setColorsText] = useState('')
  const [details, setDetails] = useState([])        // [{key, value}, …]
  const [colorImages, setColorImages] = useState({}) // {colorName → imageIndex}

  useEffect(() => {
    if (!isAdmin) { navigate('/admin/login'); return }
    setPendingFiles([])
    const carriedError = location.state?.error ?? ''
    setErrorMsg(carriedError)
    setSaveState(carriedError ? 'error' : null)
    const load = isNew
      ? Promise.resolve({ ...(location.state?.clone ?? {}), images: [], status: 'draft' })
      : fetchAdminProduct(id, token)
    load.then(p => {
      if (!p) { navigate('/admin/products'); return }
      setProduct(p)
      setName(p.name ?? '')
      setCategory(p.category ?? 'socks')
      setPrice(String(p.price ?? ''))
      setEmoji(p.emoji ?? '')
      setInStock(p.in_stock !== false)
      setDescription(p.description ?? '')
      setSizesText((p.sizes ?? []).join('\n'))
      setColorsText((p.colors ?? []).join('\n'))
      setDetails(Object.entries(p.details ?? {}).map(([k, v]) => ({ key: k, value: v })))
      setColorImages({ ...(p.color_images ?? {}) })
      setStatus(p.status ?? 'for sale')
    }).finally(() => setLoading(false))
  }, [id, isAdmin])

  // ── Details rows ───────────────────────────────────────────────────────────

  function addDetailRow() {
    setDetails(d => [...d, { key: '', value: '' }])
  }
  function updateDetailRow(i, field, val) {
    setDetails(d => d.map((row, idx) => idx === i ? { ...row, [field]: val } : row))
  }
  function removeDetailRow(i) {
    setDetails(d => d.filter((_, idx) => idx !== i))
  }

  // ── Image management ───────────────────────────────────────────────────────

  async function handleUpload(e) {
    const files = [...(e.target.files ?? [])]
    if (!fileInputRef.current) return
    fileInputRef.current.value = ''   // reset so the same files can be re-picked
    if (!files.length) return
    if (isNew) {
      setPendingFiles(f => [...f, ...files.map(file => ({ file, url: URL.createObjectURL(file) }))])
      return
    }
    setImageUploading(true)
    setImageError('')
    try {
      for (const [i, file] of files.entries()) {
        setUploadProgress(files.length > 1 ? `${i + 1} of ${files.length}` : '')
        const result = await uploadImage(id, file, token)
        setProduct(p => ({ ...p, images: result.images }))
      }
    } catch (err) {
      if (err.message === 'Unauthorized') { navigate('/admin/login'); return }
      setImageError(err.message)
    } finally {
      setImageUploading(false)
      setUploadProgress('')
    }
  }

  async function handleRemoveImage(index) {
    if (!window.confirm('Remove this photo?')) return
    setRemovingIndex(index)
    setImageError('')
    try {
      if (isNew) {
        URL.revokeObjectURL(pendingFiles[index].url)
        setPendingFiles(f => f.filter((_, i) => i !== index))
      } else {
        const result = await removeImage(id, index, token)
        setProduct(p => ({ ...p, images: result.images }))
      }
      // Adjust color_images in form state to match what the server returned
      setColorImages(ci => {
        const updated = {}
        for (const [color, idx] of Object.entries(ci)) {
          if (idx === index) continue      // dropped
          updated[color] = idx > index ? idx - 1 : idx
        }
        return updated
      })
    } catch (err) {
      if (err.message === 'Unauthorized') { navigate('/admin/login'); return }
      setImageError(err.message)
    } finally {
      setRemovingIndex(null)
    }
  }

  // ── Save ───────────────────────────────────────────────────────────────────

  // Create the product (as a hidden draft), upload the queued photos, then apply the chosen status.
  // Returns false if it had to stop part-way (the product then exists and is reopened for editing).
  async function createNew(payload) {
    const created = await createProduct({ ...payload, images: [] }, token)
    try {
      for (const { file } of pendingFiles) await uploadImage(created.id, file, token)
      if (status !== 'draft') await updateProductStatus(created.id, status, token)
      return true
    } catch (err) {
      if (err.message === 'Unauthorized') throw err
      // Reopen as a normal edit so pressing Save again can't create a duplicate
      navigate(`/admin/product/${created.id}`, {
        replace: true,
        state: { error: `${created.id} was created as a draft, but: ${err.message}` },
      })
      return false
    }
  }

  async function handleSave(e) {
    e.preventDefault()
    setSaving(true)
    setSaveState(null)
    setErrorMsg('')

    // Rebuild color_images keeping only colors still in the list
    const colors = colorsText.split('\n').map(s => s.trim()).filter(Boolean)
    const newColorImages = {}
    for (const c of colors) {
      if (colorImages[c] !== undefined) newColorImages[c] = colorImages[c]
    }

    const payload = {
      name: name.trim(),
      category,
      price: parseFloat(price) || 0,
      emoji,
      in_stock: inStock,
      description,
      sizes: sizesText.split('\n').map(s => s.trim()).filter(Boolean),
      colors,
      details: Object.fromEntries(
        details.filter(r => r.key.trim()).map(r => [r.key.trim(), r.value.trim()])
      ),
      color_images: newColorImages,
      images: product.images ?? [],
    }

    try {
      if (isNew) {
        if (!(await createNew(payload))) return
      } else {
        await updateProduct(id, payload, token)
        if (status !== savedStatus) await updateProductStatus(id, status, token)
      }
      // Navigate back to the product list on success
      navigate('/admin/products')
    } catch (err) {
      if (err.message === 'Unauthorized') {
        setErrorMsg('Invalid token — please log in again.')
        navigate('/admin/login')
      } else {
        setErrorMsg(err.message)
        setSaveState('error')
      }
    } finally {
      setSaving(false)
    }
  }

  // ── Render ─────────────────────────────────────────────────────────────────

  if (loading) {
    return (
      <div className={styles.page}>
        <p className={styles.msg}>Loading…</p>
      </div>
    )
  }

  const colors = colorsText.split('\n').map(s => s.trim()).filter(Boolean)
  const images = isNew ? pendingFiles.map(f => f.url) : (product?.images ?? [])
  const savedStatus = product?.status ?? 'for sale'

  return (
    <div className={styles.page}>
      {/* Top bar */}
      <div className={styles.topbar}>
        <div className={styles.topbarLeft}>
          <Link to="/admin/products" className={styles.navLink}>← Products</Link>
          <span className={styles.breadcrumb}>{isNew ? 'New product' : id}</span>
          {!isNew && (
            <span className={savedStatus === 'for sale' ? styles.statusForSale : styles.statusSold}>
              {savedStatus}
            </span>
          )}
        </div>
        <div className={styles.topbarRight}>
          {!isNew && (
            <Link to={`/product/${id}`} className={styles.viewLink} target="_blank" rel="noreferrer">
              View listing ↗
            </Link>
          )}
        </div>
      </div>

      <div className={styles.inner}>
        <h1 className={styles.pageTitle}>{name || (isNew ? 'New product' : id)}</h1>

        <form onSubmit={handleSave} className={styles.form}>

          {/* ── Basic info ──────────────────────────────────────────────── */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>Basic info</h2>
            <div className={styles.grid2}>
              <label className={styles.label}>
                Name
                <input className={styles.input} value={name} onChange={e => setName(e.target.value)} required />
              </label>
              <label className={styles.label}>
                Category
                <select className={styles.select} value={category} onChange={e => setCategory(e.target.value)}>
                  {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </label>
              <label className={styles.label}>
                Price (USD)
                <input className={styles.input} type="number" step="0.01" min="0" value={price}
                  onChange={e => setPrice(e.target.value)} required />
              </label>
              <label className={styles.label}>
                Emoji
                <input className={styles.input} value={emoji} onChange={e => setEmoji(e.target.value)}
                  placeholder="e.g. 🧦" />
              </label>
            </div>
            <label className={styles.checkboxLabel}>
              <input type="checkbox" checked={inStock} onChange={e => setInStock(e.target.checked)} />
              In stock
            </label>
            <label className={styles.label}>
              Status
              <select className={styles.select} value={status} onChange={e => setStatus(e.target.value)}>
                {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </label>
          </section>

          {/* ── Description ─────────────────────────────────────────────── */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>Description</h2>
            <p className={styles.hint}>
              Each line break is shown as-is. Use a <strong>blank line</strong> between sections
              to create a bold section header (e.g. "Quality &amp; Materials" on its own line,
              then the details below it).
            </p>
            <textarea
              className={styles.textarea}
              rows={14}
              value={description}
              onChange={e => setDescription(e.target.value)}
            />
          </section>

          {/* ── Sizes & Colors ──────────────────────────────────────────── */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>Sizes &amp; colors</h2>
            <div className={styles.grid2}>
              <label className={styles.label}>
                Sizes <span className={styles.sub}>(one per line)</span>
                <textarea className={styles.textareaSm} rows={6} value={sizesText}
                  onChange={e => setSizesText(e.target.value)} />
              </label>
              <label className={styles.label}>
                Colors <span className={styles.sub}>(one per line)</span>
                <textarea className={styles.textareaSm} rows={6} value={colorsText}
                  onChange={e => setColorsText(e.target.value)} />
              </label>
            </div>
          </section>

          {/* ── Color → photo ───────────────────────────────────────────── */}
          {colors.length >= 2 && images.length > 0 && (
            <section className={styles.section}>
              <h2 className={styles.sectionTitle}>Color → photo</h2>
              <p className={styles.hint}>
                Which gallery photo shows when a color is selected.
                Photos are numbered 0–{images.length - 1}.
              </p>
              {/* Thumbnail strip */}
              <div className={styles.thumbStrip}>
                {images.map((src, i) => (
                  <div key={i} className={styles.thumbItem}>
                    <img src={src} alt={`Photo ${i}`} className={styles.thumbImg} />
                    <span className={styles.thumbNum}>{i}</span>
                  </div>
                ))}
              </div>
              {/* Per-color selectors */}
              <div className={styles.colorMappings}>
                {colors.map(color => (
                  <div key={color} className={styles.colorRow}>
                    <span className={styles.colorName}>{color}</span>
                    <select
                      className={styles.selectSm}
                      value={colorImages[color] ?? ''}
                      onChange={e => setColorImages(ci => ({
                        ...ci,
                        [color]: e.target.value === '' ? undefined : parseInt(e.target.value, 10)
                      }))}
                    >
                      <option value="">— default —</option>
                      {images.map((_, i) => (
                        <option key={i} value={i}>Photo {i}</option>
                      ))}
                    </select>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* ── Item specifics ──────────────────────────────────────────── */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>Item specifics</h2>
            {details.length > 0 && (
              <table className={styles.detailsTable}>
                <thead>
                  <tr>
                    <th>Label</th>
                    <th>Value</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {details.map((row, i) => (
                    <tr key={i}>
                      <td>
                        <input className={styles.inputSm}
                          value={row.key} placeholder="Label"
                          onChange={e => updateDetailRow(i, 'key', e.target.value)} />
                      </td>
                      <td>
                        <input className={styles.inputSm}
                          value={row.value} placeholder="Value"
                          onChange={e => updateDetailRow(i, 'value', e.target.value)} />
                      </td>
                      <td>
                        <button type="button" className={styles.removeBtn}
                          onClick={() => removeDetailRow(i)}>✕</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            <button type="button" className={styles.addRowBtn} onClick={addDetailRow}>
              + Add row
            </button>
          </section>

          {/* ── Images ──────────────────────────────────────────────────── */}
          <section className={styles.section}>
            <h2 className={styles.sectionTitle}>
              Images <span className={styles.sub}>({images.length} photo{images.length !== 1 ? 's' : ''})</span>
            </h2>

            {imageError && <p className={styles.errorMsg}>{imageError}</p>}

            {images.length > 0 && (
              <div className={styles.imagesGrid}>
                {images.map((src, i) => (
                  <div key={src} className={styles.imageItem}>
                    <img src={src} alt={`Photo ${i}`} className={styles.imageThumb} />
                    <span className={styles.imageNum}>{i}</span>
                    <button
                      type="button"
                      className={styles.removeImageBtn}
                      onClick={() => handleRemoveImage(i)}
                      disabled={removingIndex !== null}
                      title="Remove photo"
                    >
                      {removingIndex === i ? '…' : '✕'}
                    </button>
                  </div>
                ))}
              </div>
            )}

            {/* Hidden file input */}
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              multiple
              style={{ display: 'none' }}
              onChange={handleUpload}
            />
            <button
              type="button"
              className={styles.uploadBtn}
              onClick={() => fileInputRef.current?.click()}
              disabled={imageUploading}
            >
              {imageUploading ? `Uploading${uploadProgress ? ' ' + uploadProgress : ''}…` : '+ Add photos'}
            </button>
            <p className={styles.hint}>JPEG, PNG or WebP · select several at once · large photos are resized automatically</p>
          </section>

          {/* ── Save bar ────────────────────────────────────────────────── */}
          <div className={styles.saveBar}>
            {saveState === 'error' && <p className={styles.errorMsg}>{errorMsg}</p>}
            <div className={styles.saveActions}>
              <Link to="/admin/products" className={styles.cancelBtn}>Cancel</Link>
              <button type="submit" className={styles.saveBtn} disabled={saving}>
                {saving ? 'Saving…' : isNew ? 'Create product' : 'Save changes'}
              </button>
            </div>
          </div>

        </form>
      </div>
    </div>
  )
}
