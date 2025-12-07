import { apiClient, createUrl } from '@/utils/apiClient'
import type { SearchHistoryEntry } from '@/types/rag'

const API_BASE =
  (import.meta.env.VITE_RAG_API_BASE_URL as string | undefined) || '/api'
const HISTORY_ENDPOINT =
  (import.meta.env.VITE_HISTORY_ENDPOINT as string | undefined) || '/history'

export const fetchHistoryEntries = async (): Promise<SearchHistoryEntry[]> => {
  const url = createUrl(HISTORY_ENDPOINT, API_BASE)
  const payload = await apiClient.get<unknown[]>(url)
  return Array.isArray(payload) ? payload.map(normalizeHistoryEntry) : []
}

export const deleteHistoryEntry = async (id: number): Promise<void> => {
  const url = createUrl(`${HISTORY_ENDPOINT}/${id}`, API_BASE)
  return apiClient.delete(url)
}

const normalizeHistoryEntry = (entry: any): SearchHistoryEntry => {
  const pages = Array.isArray(entry?.pages)
    ? entry.pages.map((page: any) => ({
        url: page?.url ?? '',
        title: page?.title,
        publishedAt: page?.published_at ?? page?.publishedAt,
        summary: page?.summary,
        accepted: page?.accepted ?? false,
      }))
    : []

  return {
    id: Number(entry?.id ?? 0),
    query: entry?.query ?? '',
    queryHelpers: Array.isArray(entry?.query_helpers)
      ? entry.query_helpers
      : entry?.queryHelpers ?? [],
    pages,
    finalResponse: entry?.final_response ?? entry?.finalResponse ?? '',
    summarize: entry?.summarize,
    createdAt: entry?.created_at ?? entry?.createdAt ?? new Date().toISOString(),
  }
}
