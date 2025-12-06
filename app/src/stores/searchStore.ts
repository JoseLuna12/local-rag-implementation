import { defineStore } from 'pinia'
import { fetchSourceSnippets, askQuestion, streamQuestion } from '@/services/ragClient'
import {
  fetchHistoryEntries,
  saveHistoryEntry,
  deleteHistoryEntry as deleteHistoryEntryRequest,
} from '@/services/historyApi'
import { useConfigStore } from './configStore'
import type {
  SearchHistoryEntry,
  SearchResult,
  SearchStatus,
  SourceLink,
  StatusPayload,
  TokenUsage,
} from '@/types/rag'

type SearchState = {
  status: SearchStatus
  answer: string
  sources: SourceLink[]
  results: SearchResult[]
  usage: TokenUsage | null
  error: string | null
  history: SearchHistoryEntry[]
  lastQuery: string
  activeResultId: number | null
  initialized: boolean
  controller: AbortController | null
  pipelineStatus: StatusPayload | null
}

export const useSearchStore = defineStore('search', {
  state: (): SearchState => ({
    status: 'idle',
    answer: '',
    sources: [],
    results: [],
    usage: null,
    error: null,
    history: [],
    lastQuery: '',
    activeResultId: null,
    initialized: false,
    controller: null,
    pipelineStatus: null,
  }),
  getters: {
    hasResults: (state) => state.status === 'success' && !!state.answer,
    isLoading: (state) => state.status === 'loading',
    suggestions:
      (state) =>
      (term: string, max = 4) => {
        const lowered = term.trim().toLowerCase()
        const unique = new Set<string>()
        const matches: string[] = []
        for (const entry of state.history) {
          if (
            (!lowered || entry.query.toLowerCase().includes(lowered)) &&
            !unique.has(entry.query)
          ) {
            unique.add(entry.query)
            matches.push(entry.query)
          }
          if (matches.length >= max) break
        }
        return matches
      },
  },
  actions: {
    sortHistory(entries: SearchHistoryEntry[]) {
      return [...entries].sort(
        (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime(),
      )
    },
    async bootstrap() {
      if (this.initialized) return
      try {
        const entries = await fetchHistoryEntries()
        this.history = this.sortHistory(entries)
      } catch (error) {
        console.warn('Unable to load history', error)
      } finally {
        this.initialized = true
      }
    },
    async refreshHistory() {
      try {
        const entries = await fetchHistoryEntries()
        this.history = this.sortHistory(entries)
      } catch (error) {
        console.warn('Unable to refresh history', error)
      }
    },
    async runSearch(query: string) {
      if (!query.trim()) return

      const config = useConfigStore()
      config.hydrate()

      this.error = null
      this.answer = ''
      this.sources = []
      this.results = []
      this.usage = null
      this.status = 'loading'
      this.lastQuery = query
      this.activeResultId = null
      this.pipelineStatus = null

      if (this.controller) {
        this.controller.abort()
      }
      const controller = new AbortController()
      this.controller = controller

      try {
        if (config.streamResponses) {
          await this.runStreamFlow(query, config.maxResults, controller.signal)
        } else {
          await this.runBlockingFlow(query, config.maxResults, controller.signal)
        }

        if (!this.answer.trim()) {
          this.answer =
            "I couldn't find a clear answer in the search results. Try rephrasing your query or inspect the sources below."
        }

        this.status = 'success'
        try {
          const entry = await saveHistoryEntry({
            query,
            answer: this.answer,
            results: this.results,
          })
          this.history = this.sortHistory([entry, ...this.history]).slice(0, 20)
        } catch (error) {
          console.warn('Unable to persist search history', error)
        }
      } catch (error) {
        if (error instanceof DOMException && error.name === 'AbortError') {
          return
        }
        this.error =
          error instanceof Error
            ? error.message
            : 'Something went wrong while running your search.'
        this.status = 'error'
      } finally {
        this.controller = null
        this.pipelineStatus = null
      }
    },
    async runStreamFlow(query: string, maxResults: number, signal: AbortSignal) {
      const config = useConfigStore()
      await streamQuestion({
        query,
        maxResults,
        summarize: config.summarizeEnabled,
        signal,
        onChunk: (chunk) => {
          this.answer += chunk
        },
        onSources: async (sources) => {
          this.sources = sources
          this.results = await fetchSourceSnippets(sources, maxResults)
        },
        onUsage: (usage) => {
          this.usage = usage
        },
        onStatus: (status) => {
          this.pipelineStatus = status
        },
      })
    },
    async runBlockingFlow(query: string, maxResults: number, signal: AbortSignal) {
      const config = useConfigStore()
      const response = await askQuestion({ 
        query, 
        maxResults, 
        summarize: config.summarizeEnabled, 
        signal 
      })
      this.answer = response.answer
      this.sources = response.sources
      this.usage = response.token_usage
      this.results = await fetchSourceSnippets(response.sources, maxResults)
    },
    setActiveResult(id: number | null) {
      this.activeResultId = id
    },
    async recall(entry: SearchHistoryEntry) {
      this.answer = entry.answer
      this.results = entry.results
      this.sources = entry.results.map(({ url, title }) => ({
        url,
        title,
      }))
      this.status = 'success'
      this.error = null
      this.lastQuery = entry.query
      this.activeResultId = null
      this.usage = null
    },
    async deleteHistoryEntry(id: number) {
      try {
        await deleteHistoryEntryRequest(id)
        this.history = this.history.filter((entry) => entry.id !== id)
      } catch (error) {
        console.warn('Unable to delete history entry', error)
      }
    },
  },
})
