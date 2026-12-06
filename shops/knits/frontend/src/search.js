// Forgiving product search: every word the visitor types must match something in the product,
// allowing for small typos and plurals ("merina" → merino, "sweaters" → sweater, "braclet" → bracelet).

function normalize(text) {
  return String(text ?? '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
}

function words(text) {
  return normalize(text).split(/[^a-z0-9]+/).filter(Boolean)
}

// Levenshtein distance, giving up early once it exceeds `max`
function distance(a, b, max) {
  if (Math.abs(a.length - b.length) > max) return max + 1
  let prev = Array.from({ length: b.length + 1 }, (_, i) => i)
  for (let i = 1; i <= a.length; i++) {
    const cur = [i]
    let rowMin = i
    for (let j = 1; j <= b.length; j++) {
      cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1))
      rowMin = Math.min(rowMin, cur[j])
    }
    if (rowMin > max) return max + 1
    prev = cur
  }
  return prev[b.length]
}

// Short words must match exactly ("lure" must not find "pure"); longer ones may have 1–2 typos
function allowedTypos(term) {
  if (term.length >= 8) return 2
  if (term.length >= 5) return 1
  return 0
}

function termMatchesWord(term, word) {
  if (word.startsWith(term)) return true                 // still typing: "merin" → merino
  if (term.length >= 4 && term.endsWith('s') && word.startsWith(term.slice(0, -1))) return true  // "hats" → hat
  const max = allowedTypos(term)
  if (max === 0) return false
  if (distance(term, word, max) <= max) return true      // "merina" → merino, "sweaters" → sweater
  // typo while still typing a longer word: "braclet" → "bracelet"
  return word.length > term.length && distance(term, word.slice(0, term.length + 1), max) <= max
}

export function matchesSearch(product, query) {
  const terms = words(query)
  if (!terms.length) return true
  const keyWords = [...new Set(words([product.name, product.category, ...(product.colors ?? [])].join(' ')))]
  const descriptionWords = new Set(words(product.description))
  return terms.every(term =>
    keyWords.some(word => termMatchesWord(term, word)) ||
    // descriptions are long, so only whole meaningful words count there ("ring" must not find "earring")
    (term.length >= 4 && descriptionWords.has(term)),
  )
}
