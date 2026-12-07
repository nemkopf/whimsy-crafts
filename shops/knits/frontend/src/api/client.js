import { shrinkImage, MAX_UPLOAD_BYTES } from '../imageResize'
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
 * Create a Stripe Checkout Session for the given cart items.
 * Returns { url, order_id } — redirect the browser to `url`.
 */
export async function createCheckoutSession(items, customerEmail = '') {
  const res = await fetch(`${BASE}/payments/checkout-session`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ items, customer_email: customerEmail }),
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Checkout failed (${res.status})`)
  }
  return res.json()
}

/**
 * Create a new product as a hidden draft. Returns the saved product (with its new id).
 */
export async function createProduct(data, token) {
  const res = await fetch(`${BASE}/products/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Admin-Token': token,
    },
    body: JSON.stringify(data),
  })
  if (res.status === 401) throw new Error('Unauthorized')
  if (!res.ok) throw new Error(`Create failed (${res.status})`)
  return res.json()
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
  const photo = await shrinkImage(file)
  if (photo.size > MAX_UPLOAD_BYTES) {
    throw new Error(`"${file.name}" is too large to upload (${(photo.size / 1048576).toFixed(1)} MB). Try a JPEG or PNG version.`)
  }
  const data = await new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result.split(',')[1]) // strip data-URI prefix
    reader.onerror = reject
    reader.readAsDataURL(photo)
  })
  let res
  try {
    res = await fetch(`${BASE}/admin/images/${encodeURIComponent(productId)}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Admin-Token': token,
      },
      body: JSON.stringify({ content_type: photo.type || 'image/jpeg', data }),
    })
  } catch {
    // The browser reports oversized or dropped requests only as a bare "Failed to fetch"
    throw new Error(`Upload of "${file.name}" failed — check the connection and try again.`)
  }
  if (res.status === 401) throw new Error('Unauthorized')
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Upload of "${file.name}" failed (${res.status})`)
  }
  return res.json()
}

/**
 * Send a contact message about a product to the shop owner.
 */
export async function sendContactMessage({ product_id, product_name, customer_name, customer_email, message }) {
  const res = await fetch(`${BASE}/contact`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ product_id, product_name, customer_name, customer_email, message }),
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Failed to send message (${res.status})`)
  }
  return res.json()
}

/**
 * Set a product's status (e.g. "for sale", "sold").
 */
export async function fetchAdminProduct(id, token) {
  const res = await fetch(`${BASE}/products/admin/${encodeURIComponent(id)}`, {
    headers: { 'X-Admin-Token': token },
  })
  if (res.status === 401) throw new Error('Unauthorized')
  if (res.status === 404) return null
  if (!res.ok) throw new Error(`Failed to load product (${res.status})`)
  return res.json()
}

export async function fetchAllProducts(token) {
  const res = await fetch(`${BASE}/products/all`, {
    headers: { 'X-Admin-Token': token },
  })
  if (res.status === 401) throw new Error('Unauthorized')
  if (!res.ok) throw new Error(`Failed to load products (${res.status})`)
  return res.json()
}

export async function updateProductStatus(id, status, token) {
  const res = await fetch(`${BASE}/products/${encodeURIComponent(id)}/status`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'X-Admin-Token': token,
    },
    body: JSON.stringify({ status }),
  })
  if (res.status === 401) throw new Error('Unauthorized')
  if (!res.ok) throw new Error(`Status update failed (${res.status})`)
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
