// Shrink photos in the browser before uploading them.
//
// The API takes at most ~6 MB per request (an AWS Lambda limit) and photos travel as base64,
// which adds a third, so a single phone photo can be rejected outright. 1600 px on the long
// side matches the existing product photos and is plenty for the zoomable product page.

const MAX_SIDE = 1600
const QUALITY = 0.85
export const MAX_UPLOAD_BYTES = 4 * 1024 * 1024 // ~5.4 MB once base64-encoded

function toBlob(canvas, type) {
  return new Promise(resolve => canvas.toBlob(resolve, type, QUALITY))
}

export async function shrinkImage(file) {
  let bitmap
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' })
  } catch {
    return file // a format this browser can't decode (e.g. HEIC on Android) — send as-is
  }
  const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height))
  const canvas = document.createElement('canvas')
  canvas.width = Math.round(bitmap.width * scale)
  canvas.height = Math.round(bitmap.height * scale)
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#fff' // transparent areas become white rather than black in JPEG
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height)
  bitmap.close?.()

  // WebP where the browser can encode it (smaller), JPEG otherwise (older Safari)
  let blob = await toBlob(canvas, 'image/webp')
  if (blob?.type !== 'image/webp') blob = await toBlob(canvas, 'image/jpeg')
  if (!blob || blob.size >= file.size) return file // already small enough as it was

  const name = file.name.replace(/\.[^.]+$/, '') + (blob.type === 'image/webp' ? '.webp' : '.jpg')
  return new File([blob], name, { type: blob.type })
}
