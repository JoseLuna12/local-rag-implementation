export interface SourceLink {
  url: string
  title: string
  publishedAt?: string
}

export interface TokenUsage {
  prompt_eval_count?: number
  eval_count?: number
  generation_time?: number
}

export interface AskResponse {
  answer: string
  sources: SourceLink[]
  generation_time: number
  token_usage: TokenUsage
}

export interface UsageEvent {
  type: 'usage'
  data: TokenUsage
}

export interface SourcesEvent {
  type: 'sources'
  data: SourceLink[]
}

export interface ChunkEvent {
  type: 'chunk'
  data: string
}

export type PipelinePhase = 'searching' | 'reading' | 'summarizing' | 'generating'

export interface StatusPayload {
  phase: PipelinePhase
  detail?: string
  progress?: number
  total?: number
}

export interface StatusEvent {
  type: 'status'
  data: StatusPayload
}

export type StreamEvent = SourcesEvent | ChunkEvent | UsageEvent | StatusEvent

export interface SearchResult {
  id: number
  title: string
  url: string
  snippet: string
}

export interface HistoryPage {
  url: string
  title?: string
  publishedAt?: string
  summary?: string
  accepted: boolean
}

export interface SearchHistoryEntry {
  id: number
  query: string
  queryHelpers: string[]
  pages: HistoryPage[]
  finalResponse: string
  summarize?: boolean
  createdAt: string
}

export type SearchStatus = 'idle' | 'loading' | 'success' | 'error' | 'gap'

export interface ModelConfig {
  primaryModel: string
  optimizerModel: string
  summarizerModel: string
  ollamaHost: string
}
