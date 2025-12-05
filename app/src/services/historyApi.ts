import { apiClient, createUrl } from '@/utils/apiClient'
import type { SearchHistoryEntry, SearchResult } from '@/types/rag'

const HISTORY_ENDPOINT =
  (import.meta.env.VITE_HISTORY_ENDPOINT as string | undefined) || '/history'

export const fetchHistoryEntries = async (): Promise<SearchHistoryEntry[]> => {
  const url = createUrl(HISTORY_ENDPOINT)
  return apiClient.get<SearchHistoryEntry[]>(url)
}

export const saveHistoryEntry = async (payload: {
  query: string
  answer: string
  results: SearchResult[]
}): Promise<SearchHistoryEntry> => {
  const url = createUrl(HISTORY_ENDPOINT)
  return apiClient.post<SearchHistoryEntry>(url, payload)
}

export const deleteHistoryEntry = async (id: number): Promise<void> => {
  const url = createUrl(`${HISTORY_ENDPOINT}/${id}`)
  return apiClient.delete(url)
}
