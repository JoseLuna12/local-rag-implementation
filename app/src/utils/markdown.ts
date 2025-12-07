import MarkdownIt from 'markdown-it'
import type { SourceLink } from '@/types/rag'

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
  breaks: true,
})

const normalizeDomain = (raw: string) => {
  if (!raw) return ''
  const trimmed = raw.trim()
  const withScheme = /^https?:\/\//i.test(trimmed) ? trimmed : `https://${trimmed}`
  try {
    return new URL(withScheme).hostname.replace(/^www\./i, '').toLowerCase()
  } catch {
    return trimmed.replace(/^www\./i, '').split('/')[0].toLowerCase()
  }
}

export const renderMarkdown = (content: string, sources?: SourceLink[]) => {
  if (!content?.trim()) return ''
  const html = md.render(content)

  // Pre-compute source indices keyed by normalized domain so we can map jewels to evidence
  const sourceIndexByDomain = new Map<string, number>()
  const sourceTitleByDomain = new Map<string, string | undefined>()
  sources?.forEach((source, idx) => {
    const domain = normalizeDomain(source.url)
    if (!domain || sourceIndexByDomain.has(domain)) return
    sourceIndexByDomain.set(domain, idx + 1) // 1-based index for display
    sourceTitleByDomain.set(domain, source.title)
  })

  // Track any existing numeric citations so domain jewels continue the sequence
  const numericMatches = Array.from(content.matchAll(/\[(\d{1,2})\]/g))
  let nextIndex = numericMatches.length
    ? Math.max(...numericMatches.map((m) => parseInt(m[1], 10)), sources?.length || 0)
    : sources?.length || 0

  // Transform bracketed numeric citations like [1] into superscript jewels
  let transformed = html.replace(/\[(\d{1,2})\]/g, (_match, num) => {
    return `<sup class="citation-jewel" title="Source ${num}" data-source-index="${num}">${num}</sup>`
  })

  // Transform bracketed domains like [nbcnews.com] into superscript jewels with tooltips
  const domainRegex = /\[([a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.[^\]\s]+)\]/gi
  transformed = transformed.replace(domainRegex, (_match, domain) => {
    const normalized = normalizeDomain(domain)
    const mappedIndex = sourceIndexByDomain.get(normalized)
    const label = domain.replace(/^https?:\/\//i, '').replace(/^www\./i, '')
    if (mappedIndex) {
      const tooltip = sourceTitleByDomain.get(normalized) || label
      return `<sup class="citation-jewel" title="${tooltip}" data-source-index="${mappedIndex}">${mappedIndex}</sup>`
    }

    // Unmapped domains get a neutral jewel so the user knows it's unverified
    nextIndex += 1
    return `<sup class="citation-jewel unverified" title="${label}">&#9733;</sup>`
  })

  return transformed
}
