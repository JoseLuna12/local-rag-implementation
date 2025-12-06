import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
  breaks: true,
})

export const renderMarkdown = (content: string) => {
  if (!content?.trim()) return ''
  const html = md.render(content)

  // Track any existing numeric citations so domain jewels can continue the sequence
  const numericMatches = Array.from(content.matchAll(/\[(\d{1,2})\]/g))
  let nextIndex = numericMatches.length
    ? Math.max(...numericMatches.map((m) => parseInt(m[1], 10)))
    : 0

  // Transform bracketed numeric citations like [1] into superscript jewels
  let transformed = html.replace(/\[(\d{1,2})\]/g, (_match, num) => {
    return `<sup class="citation-jewel" title="Source ${num}">${num}</sup>`
  })

  // Transform bracketed domains like [nbcnews.com] into superscript jewels with tooltips
  const domainRegex = /\[([a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.[^\]\s]+)\]/gi
  transformed = transformed.replace(domainRegex, (_match, domain) => {
    nextIndex += 1
    const label = domain.replace(/^https?:\/\//i, '').replace(/^www\./i, '')
    return `<sup class="citation-jewel" title="${label}">${nextIndex}</sup>`
  })

  return transformed
}
