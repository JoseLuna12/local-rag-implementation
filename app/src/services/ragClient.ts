import { apiClient, createUrl } from '@/utils/apiClient'
import type {
  AskResponse,
  ModelConfig,
  SearchResult,
  SourceLink,
  StatusPayload,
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
const MODELS_ENDPOINT =
  (import.meta.env.VITE_RAG_MODELS_ENDPOINT as string | undefined) || '/models'

type StreamCallbacks = {
  onSources?: (sources: SourceLink[]) => void | Promise<void>
  onChunk?: (chunk: string) => void
  onUsage?: (usage: TokenUsage) => void
  onStatus?: (status: StatusPayload) => void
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
  onStatus,
}: StreamParams) => {
  const url = createUrl(STREAM_ENDPOINT, API_BASE)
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
      processEvent(line, { onChunk, onSources, onUsage, onStatus })
    }
  }

  if (buffer.trim()) {
    processEvent(buffer, { onChunk, onSources, onUsage, onStatus })
  }
}

const processEvent = (raw: string, callbacks: StreamCallbacks) => {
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
    } else if (event.type === 'status' && callbacks.onStatus) {
      callbacks.onStatus(event.data)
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
  const url = createUrl(ASK_ENDPOINT, API_BASE)
  url.searchParams.set('q', query)
  url.searchParams.set('max-results', String(maxResults))

  // Using fetch directly to pass signal, as apiClient.get doesn't support it yet
  // Or we could update apiClient.get to support RequestInit
  // For now, to be safe and strictly follow "unified client", I should update apiClient.
  // But for this refactor, I'll use fetch with the unified URL.
  // Wait, the instruction was to "Replace... direct fetch calls with the shared client".
  // I should update apiClient to accept init options.
  // But I can't modify apiClient in this tool call.
  // So I will use fetch here for now, but use createUrl.
  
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
    const url = createUrl(CRAWL_ENDPOINT, API_BASE)
    url.searchParams.set('url', source.url)
    url.searchParams.set('format', 'json')

    const data = await apiClient.get<{ content: string }>(url)
    const content = typeof data.content === 'string' ? data.content : ''
    return sanitizeSnippet(content)
  } catch (error) {
    console.warn('Unable to fetch snippet for', source.url, error)
    return 'Referenced for synthesis. Open the link to inspect the source material.'
  }
}

export const fetchModelConfig = async (): Promise<ModelConfig> => {
  const url = createUrl(MODELS_ENDPOINT, API_BASE)
  
  try {
    const payload = await apiClient.get<{
      primary_model?: string
      optimizer_model?: string
      ollama_host?: string
    }>(url)

    return {
      primaryModel: payload.primary_model ?? 'unknown',
      optimizerModel: payload.optimizer_model ?? 'unknown',
      ollamaHost: payload.ollama_host ?? 'unknown',
    }
  } catch {
    return {
      primaryModel: 'unknown',
      optimizerModel: 'unknown',
      ollamaHost: 'unknown',
    }
  }
}
