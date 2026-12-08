// Anonymous visitor analytics.
//
// Events are batched and sent to the API's /events endpoint, which writes one JSON line per
// event to CloudWatch Logs. Nothing here is visible to the visitor, and every function is
// wrapped so that a tracking failure can never break the page.
//
// Privacy: visitors are identified only by random ids. Form contents are never recorded —
// the one exception is the product search box, which is tracked deliberately.

const APP = 'jewelry'
const ENDPOINT = `${import.meta.env.VITE_API_URL}/events`
const API_BASE = import.meta.env.VITE_API_URL
const FLUSH_MS = 5000
const MAX_QUEUE = 300
const SLOW_API_MS = 3000

let queue = []
let seq = 0
let sid = ''
let vid = ''
let started = false
let family = false        // this browser belongs to the family (admin login or ?family=1)
let page = null           // { path, startedAt, maxScroll } for the page currently shown
const nativeFetch = typeof window !== 'undefined' && window.fetch ? window.fetch.bind(window) : null

function safe(fn) {
  try { return fn() } catch { return undefined }
}

function randomId() {
  return safe(() => crypto.randomUUID()) ?? `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`
}

// Returns [id, existedBefore]
function storedId(storage, key) {
  const existing = safe(() => window[storage].getItem(key))
  if (existing) return [existing, true]
  const id = randomId()
  safe(() => window[storage].setItem(key, id))
  return [id, false]
}

function short(s, n = 80) {
  return typeof s === 'string' ? s.replace(/\s+/g, ' ').trim().slice(0, n) : s
}

export function track(type, props = {}) {
  safe(() => {
    // Only customer-facing pages are tracked, never the admin screens
    if (!started || queue.length >= MAX_QUEUE || location.pathname.startsWith('/admin')) return
    queue.push({
      type,
      ...(family ? { family: true } : {}),
      seq: seq++,
      ts: new Date().toISOString(),
      path: location.pathname + location.search,
      ...props,
    })
  })
}

function send(batch, useBeacon) {
  const body = JSON.stringify({ app: APP, sid, vid, events: batch })
  // text/plain keeps this a CORS "simple request" (no preflight) and lets sendBeacon deliver it
  if (useBeacon && navigator.sendBeacon) {
    if (navigator.sendBeacon(ENDPOINT, new Blob([body], { type: 'text/plain' }))) return
  }
  nativeFetch?.(ENDPOINT, { method: 'POST', mode: 'no-cors', keepalive: true, body, headers: { 'Content-Type': 'text/plain' } })
    .catch(() => {})
}

function flush(useBeacon = false) {
  safe(() => {
    while (queue.length) send(queue.splice(0, 40), useBeacon)
  })
}

function scrollPercent() {
  const doc = document.documentElement
  const scrollable = doc.scrollHeight - window.innerHeight
  return scrollable <= 0 ? 100 : Math.round((window.scrollY / scrollable) * 100)
}

// Summarise the page being left: how long it was open and how far down it was scrolled
function endPage(reason) {
  if (!page) return
  track('page_leave', {
    page: page.path,
    seconds: Math.round((Date.now() - page.startedAt) / 1000),
    max_scroll_pct: page.maxScroll,
    reason,
  })
}

// Call on every client-side route change (and once on first render)
export function trackPageView() {
  safe(() => {
    const path = location.pathname + location.search
    if (page?.path === path) return
    endPage('navigate')
    page = { path, startedAt: Date.now(), maxScroll: 0 }
    track('page_view', { title: document.title })
  })
}

function describe(el) {
  // Never read what's inside form fields — only which field was clicked
  const isField = /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)
  return {
    tag: el.tagName.toLowerCase(),
    text: isField ? undefined : short(el.innerText || ''),
    label: short(el.getAttribute('aria-label') || el.getAttribute('alt') || el.getAttribute('title') || el.getAttribute('placeholder') || ''),
    href: el.getAttribute('href') || undefined,
    name: el.getAttribute('name') || undefined,
    input_type: el.tagName === 'INPUT' ? el.type : undefined,
  }
}

// The family tag is stored per site, so a tagged browser passes it along on links
// to our other sites (landing <-> shops).
function carryFamilyTag(e) {
  if (!family) return
  const link = e.target.closest?.('a[href]')
  if (!link) return
  const url = new URL(link.href, location.href)
  if (url.hostname === location.hostname || !/(^|\.)whimsy-crafts\.com$/.test(url.hostname)) return
  url.searchParams.set('family', '1')
  link.href = url.toString()
}

function setUpClicks() {
  // Capture phase, so the link is rewritten before the browser follows it
  document.addEventListener('click', e => safe(() => carryFamilyTag(e)), true)
  document.addEventListener('auxclick', e => safe(() => carryFamilyTag(e)), true)

  let last = { el: null, at: 0, count: 0 }
  document.addEventListener('click', e => safe(() => {
    const el = e.target.closest('a, button, [role="button"], input, select, textarea, label, img, summary') ?? e.target
    track('click', describe(el))
    // Three or more clicks on the same thing within a second usually means "this isn't working"
    const now = Date.now()
    last = last.el === el && now - last.at < 1000 ? { el, at: now, count: last.count + 1 } : { el, at: now, count: 1 }
    if (last.count === 3) track('rage_click', describe(el))
  }), true)
}

function setUpErrors() {
  window.addEventListener('error', e => safe(() => {
    if (e.target && e.target !== window) {
      // A resource (image, script, stylesheet) failed to load
      track('resource_error', { tag: e.target.tagName?.toLowerCase(), src: e.target.currentSrc || e.target.src || e.target.href })
    } else {
      track('js_error', {
        message: short(e.message, 300),
        source: e.filename,
        line: e.lineno,
        col: e.colno,
        stack: short(e.error?.stack, 1000),
      })
    }
    flush()
  }), true)
  window.addEventListener('unhandledrejection', e => safe(() => {
    track('js_error', { message: short(String(e.reason?.message ?? e.reason), 300), stack: short(e.reason?.stack, 1000), kind: 'unhandledrejection' })
    flush()
  }))
}

// Time every API call the site makes (status, duration) without touching the API client code
function setUpApiTiming() {
  if (!nativeFetch || !API_BASE) return
  window.fetch = function (input, init) {
    const url = safe(() => typeof input === 'string' ? input : input.url) ?? ''
    if (!url.startsWith(API_BASE) || url.startsWith(ENDPOINT)) return nativeFetch(input, init)
    const startedAt = performance.now()
    const method = (init?.method || 'GET').toUpperCase()
    const endpoint = url.slice(API_BASE.length)
    return nativeFetch(input, init).then(
      res => {
        const ms = Math.round(performance.now() - startedAt)
        track('api', { method, endpoint, status: res.status, ms, slow: ms > SLOW_API_MS || undefined })
        return res
      },
      err => {
        track('api', { method, endpoint, status: 0, ms: Math.round(performance.now() - startedAt), error: short(String(err?.message ?? err), 200) })
        flush()
        throw err
      },
    )
  }
}

function setUpPerformance() {
  const report = () => safe(() => {
    const nav = performance.getEntriesByType('navigation')[0]
    if (!nav) return
    track('page_load_timing', {
      ttfb_ms: Math.round(nav.responseStart),
      dom_ready_ms: Math.round(nav.domContentLoadedEventEnd),
      load_ms: Math.round(nav.loadEventEnd),
      transfer_kb: Math.round((nav.transferSize || 0) / 1024),
      nav_type: nav.type,
    })
  })
  if (document.readyState === 'complete') setTimeout(report, 0)
  else window.addEventListener('load', () => setTimeout(report, 0), { once: true })

  // Largest Contentful Paint: when the main content (usually the hero or product photo) appeared
  safe(() => {
    let lcp = null
    new PerformanceObserver(list => {
      const entries = list.getEntries()
      lcp = entries[entries.length - 1]
    }).observe({ type: 'largest-contentful-paint', buffered: true })
    addEventListener('visibilitychange', () => safe(() => {
      if (document.visibilityState === 'hidden' && lcp) {
        track('largest_paint', { ms: Math.round(lcp.startTime), element: lcp.element?.tagName?.toLowerCase(), url: lcp.url || undefined })
        lcp = null
      }
    }))
  })
}

function setUpLifecycle() {
  addEventListener('scroll', () => safe(() => {
    if (page) page.maxScroll = Math.max(page.maxScroll, scrollPercent())
  }), { passive: true })
  // Visitors on phones rarely "close" a page — they switch apps. Hidden is the last reliable moment.
  addEventListener('visibilitychange', () => safe(() => {
    if (document.visibilityState === 'hidden') {
      endPage('hidden')
      flush(true)
    } else {
      track('page_return')
      if (page) page.startedAt = Date.now()
    }
  }))
  addEventListener('pagehide', () => flush(true))
  setInterval(() => flush(), FLUSH_MS)
}

const FAMILY_KEY = 'wc_family'

// Tag this browser as a family device so its visits can be told apart from customers'.
// Called on admin login; any site can also be tagged by opening it once with ?family=1
// (?family=0 removes the tag). Browsers keep this per site, so each site is tagged separately.
export function markFamilyDevice() {
  family = true
  safe(() => localStorage.setItem(FAMILY_KEY, '1'))
}

export function initAnalytics() {
  safe(() => {
    if (started || typeof window === 'undefined') return
    started = true
    let returning
    ;[vid, returning] = storedId('localStorage', 'wc_vid')
    ;[sid] = storedId('sessionStorage', 'wc_sid')

    const params = new URLSearchParams(location.search)
    if (params.get('family') === '1') markFamilyDevice()
    if (params.get('family') === '0') safe(() => localStorage.removeItem(FAMILY_KEY))
    family = safe(() => localStorage.getItem(FAMILY_KEY) === '1') ?? false
    if (params.has('family')) {
      // Drop it from the address bar so a shared link can't tag a customer's browser
      params.delete('family')
      const query = params.toString()
      safe(() => history.replaceState(history.state, '', location.pathname + (query ? `?${query}` : '') + location.hash))
    }
    track('session_page_load', {
      referrer: document.referrer || undefined,
      src: params.get('src') || params.get('utm_source') || params.get('ref') || undefined,
      returning_visitor: returning,
      screen: `${screen.width}x${screen.height}`,
      viewport: `${innerWidth}x${innerHeight}`,
      dpr: devicePixelRatio,
      touch: navigator.maxTouchPoints > 0,
      lang: navigator.language,
      tz: safe(() => Intl.DateTimeFormat().resolvedOptions().timeZone),
      connection: navigator.connection?.effectiveType,
    })

    setUpErrors()
    setUpApiTiming()
    setUpClicks()
    setUpPerformance()
    setUpLifecycle()
    trackPageView()
  })
}
