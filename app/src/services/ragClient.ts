import type {
  AskResponse,
  SearchResult,
  SourceLink,
  TokenUsage,
} from '@/types/rag'

const API_BASE =
  (import.meta.env.VITE_RAG_API_BASE_URL as string | undefined) ||
  'http://localhost:8000'
const STREAM_ENDPOINT =
  (import.meta.env.VITE_RAG_STREAM_ENDPOINT as string | undefined) ||
  '/ask_stream'
const ASK_ENDPOINT =
  (import.meta.env.VITE_RAG_ASK_ENDPOINT as string | undefined) || '/ask'
const CRAWL_ENDPOINT =
  (import.meta.env.VITE_RAG_CRAWL_ENDPOINT as string | undefined) || '/crawl'

type StreamCallbacks = {
  onSources?: (sources: SourceLink[]) => void | Promise<void>
  onChunk?: (chunk: string) => void
  onUsage?: (usage: TokenUsage) => void
}

type StreamParams = {
  query: string
  maxResults: number
  signal?: AbortSignal
} & StreamCallbacks

type AskParams = {
  query: string
  maxResults: number
  signal?: AbortSignal
}

const composeUrl = (endpoint: string) => {
  try {
    return new URL(endpoint, API_BASE).toString()
  } catch {
    return `${API_BASE}${endpoint}`
  }
}

const sanitizeSnippet = (content: string) => {
  const stripped = content
    .replace(/\[(.*?)\]\(.*?\)/g, '$1')
    .replace(/[`*_>#\-]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()

  if (!stripped) {
    return 'Context captured from the crawled page.'
  }

  if (stripped.length <= 220) {
    return stripped
  }

  return `${stripped.slice(0, 220).trim()}…`
}

export const streamQuestion = async ({
  query,
  maxResults,
  signal,
  onChunk,
  onSources,
  onUsage,
}: StreamParams) => {
  const url = new URL(composeUrl(STREAM_ENDPOINT))
  url.searchParams.set('q', query)
  url.searchParams.set('max-results', String(maxResults))

  const response = await fetch(url, { signal })

  if (!response.ok || !response.body) {
    throw new Error('Unable to start streaming response.')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { value, done } = await reader.read()
    if (done) {
      break
    }

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    for (const line of lines) {
      processEvent(line, { onChunk, onSources, onUsage })
    }
  }

  if (buffer.trim()) {
    processEvent(buffer, { onChunk, onSources, onUsage })
  }
}

const processEvent = (
  raw: string,
  callbacks: StreamCallbacks,
) => {
  const payload = raw.trim()
  if (!payload) return

  try {
    const event = JSON.parse(payload)
    if (event.type === 'sources' && callbacks.onSources) {
      callbacks.onSources(event.data)
    } else if (event.type === 'chunk' && callbacks.onChunk) {
      callbacks.onChunk(event.data)
    } else if (event.type === 'usage' && callbacks.onUsage) {
      callbacks.onUsage(event.data)
    }
  } catch {
    console.warn('Failed to parse stream event', payload)
  }
}

export const askQuestion = async ({
  query,
  maxResults,
  signal,
}: AskParams): Promise<AskResponse> => {
  const url = new URL(composeUrl(ASK_ENDPOINT))
  url.searchParams.set('q', query)
  url.searchParams.set('max-results', String(maxResults))

  const response = await fetch(url, { signal })
  if (!response.ok) {
    throw new Error('The API returned an error. Try again later.')
  }

  return (await response.json()) as AskResponse
}

export const fetchSourceSnippets = async (
  sources: SourceLink[],
  limit: number,
): Promise<SearchResult[]> => {
  const relevant = sources.slice(0, limit)
  const enriched: SearchResult[] = []

  for (const [index, source] of relevant.entries()) {
    const snippet = await fetchSnippet(source)
    enriched.push({
      id: index + 1,
      title: source.title || `Result ${index + 1}`,
      url: source.url,
      snippet,
    })
  }

  return enriched
}

const fetchSnippet = async (source: SourceLink): Promise<string> => {
  try {
    const url = new URL(composeUrl(CRAWL_ENDPOINT))
    url.searchParams.set('url', source.url)
    url.searchParams.set('format', 'json')

    const response = await fetch(url.toString(), { method: 'GET' })
    if (!response.ok) {
      throw new Error('Failed to crawl source')
    }
    const data = await response.json()
    const content = typeof data.content === 'string' ? data.content : ''
    return sanitizeSnippet(content)
  } catch (error) {
    console.warn('Unable to fetch snippet for', source.url, error)
    return 'Referenced for synthesis. Open the link to inspect the source material.'
  }
}
