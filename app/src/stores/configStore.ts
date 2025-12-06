import { defineStore } from 'pinia'

type ConfigState = {
  streamResponses: boolean
  maxResults: number
  suggestionsEnabled: boolean
  summarizeEnabled: boolean
  hydrated: boolean
}

const STORAGE_KEY = 'rag-ui-config'

export const useConfigStore = defineStore('config', {
  state: (): ConfigState => ({
    streamResponses: true,
    maxResults: 5,
    suggestionsEnabled: true,
    summarizeEnabled: false,
    hydrated: false,
  }),
  actions: {
    hydrate() {
      if (this.hydrated || typeof window === 'undefined') return
      const raw = localStorage.getItem(STORAGE_KEY)
      if (raw) {
        try {
          const parsed = JSON.parse(raw) as Partial<ConfigState>
          this.streamResponses =
            typeof parsed.streamResponses === 'boolean'
              ? parsed.streamResponses
              : this.streamResponses
          this.maxResults =
            typeof parsed.maxResults === 'number' ? parsed.maxResults : this.maxResults
          this.suggestionsEnabled =
            typeof parsed.suggestionsEnabled === 'boolean'
              ? parsed.suggestionsEnabled
              : this.suggestionsEnabled
          this.summarizeEnabled =
            typeof parsed.summarizeEnabled === 'boolean'
              ? parsed.summarizeEnabled
              : this.summarizeEnabled
        } catch {
          /* ignore corrupted config */
        }
      }
      this.hydrated = true
    },
    setStreamResponses(next: boolean) {
      this.streamResponses = next
      this.persist()
    },
    setMaxResults(next: number) {
      const value = Math.min(10, Math.max(1, Math.round(next)))
      this.maxResults = value
      this.persist()
    },
    setSuggestionsEnabled(next: boolean) {
      this.suggestionsEnabled = next
      this.persist()
    },
    setSummarizeEnabled(next: boolean) {
      this.summarizeEnabled = next
      this.persist()
    },
    persist() {
      if (typeof window === 'undefined') return
      const payload = {
        streamResponses: this.streamResponses,
        maxResults: this.maxResults,
        suggestionsEnabled: this.suggestionsEnabled,
        summarizeEnabled: this.summarizeEnabled,
      }
      localStorage.setItem(STORAGE_KEY, JSON.stringify(payload))
    },
  },
})
