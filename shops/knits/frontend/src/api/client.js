// Base URL comes from the .env file.
// In development: /api (proxied by Vite to http://127.0.0.1:8000)
// In production: the full API Gateway URL
const BASE = import.meta.env.VITE_API_URL

/**
 * Fetch all products.
 * Returns an array of product objects.
 */
export async function fetchProducts() {
  const res = await fetch(`${BASE}/products/`)
  if (!res.ok) throw new Error(`Failed to load products (${res.status})`)
  return res.json()
}

/**
 * Fetch a single product by its ID.
 * Returns the product object, or null if not found (404).
 */
export async function fetchProduct(id) {
  const res = await fetch(`${BASE}/products/${encodeURIComponent(id)}`)
  if (res.status === 404) return null
  if (!res.ok) throw new Error(`Failed to load product (${res.status})`)
  return res.json()
}

// ── Admin ─────────────────────────────────────────────────────────────────────

/**
 * Verify an admin token against the API.
 * Returns true if valid, false if 401.
 */
export async function pingAdmin(token) {
  const res = await fetch(`${BASE}/admin/ping`, {
    headers: { 'X-Admin-Token': token },
  })
  return res.ok
}

/**
 * Full-replace a product. Throws on 401 or other errors.
 */
export async function updateProduct(id, data, token) {
  const res = await fetch(`${BASE}/products/${encodeURIComponent(id)}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'X-Admin-Token': token,
    },
    body: JSON.stringify(data),
  })
  if (res.status === 401) throw new Error('Unauthorized')
  if (!res.ok) throw new Error(`Save failed (${res.status})`)
  return res.json()
}

/**
 * Upload a new image for a product.
 * `file` is a browser File object.
 * Returns { images: [...] } with the updated image list.
 */
export async function uploadImage(productId, file, token) {
  // Read as base64
  const data = await new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result.split(',')[1]) // strip data-URI prefix
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
  const res = await fetch(`${BASE}/admin/images/${encodeURIComponent(productId)}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Admin-Token': token,
    },
    body: JSON.stringify({ content_type: file.type || 'image/jpeg', data }),
  })
  if (res.status === 401) throw new Error('Unauthorized')
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Upload failed (${res.status})`)
  }
  return res.json()
}

/**
 * Remove the image at `index` from a product's image list.
 * Returns { images: [...] } with the updated image list.
 */
export async function removeImage(productId, index, token) {
  const res = await fetch(
    `${BASE}/admin/images/${encodeURIComponent(productId)}/${index}`,
    {
      method: 'DELETE',
      headers: { 'X-Admin-Token': token },
    },
  )
  if (res.status === 401) throw new Error('Unauthorized')
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Remove failed (${res.status})`)
  }
  return res.json()
}
