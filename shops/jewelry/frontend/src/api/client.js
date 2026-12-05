const BASE = import.meta.env.VITE_API_URL

export async function fetchProducts() {
  const res = await fetch(`${BASE}/products/`)
  if (!res.ok) throw new Error(`Failed to load products (${res.status})`)
  return res.json()
}

export async function fetchProduct(id) {
  const res = await fetch(`${BASE}/products/${encodeURIComponent(id)}`)
  if (res.status === 404) return null
  if (!res.ok) throw new Error(`Failed to load product (${res.status})`)
  return res.json()
}

export async function pingAdmin(token) {
  const res = await fetch(`${BASE}/admin/ping`, {
    headers: { 'X-Admin-Token': token },
  })
  return res.ok
}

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

export async function uploadImage(productId, file, token) {
  const data = await new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result.split(',')[1])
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
