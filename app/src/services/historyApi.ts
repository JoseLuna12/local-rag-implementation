import type { SearchHistoryEntry, SearchResult } from '@/types/rag'

const HISTORY_ENDPOINT =
  (import.meta.env.VITE_HISTORY_ENDPOINT as string | undefined) || '/history'

export const fetchHistoryEntries = async (): Promise<SearchHistoryEntry[]> => {
  const response = await fetch(HISTORY_ENDPOINT, {
    headers: { Accept: 'application/json' },
  })

  if (!response.ok) {
    throw new Error('Unable to load search history.')
  }

  return (await response.json()) as SearchHistoryEntry[]
}

export const saveHistoryEntry = async (payload: {
  query: string
  answer: string
  results: SearchResult[]
}): Promise<SearchHistoryEntry> => {
  const response = await fetch(HISTORY_ENDPOINT, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json',
    },
    body: JSON.stringify(payload),
  })

  if (!response.ok) {
    throw new Error('Unable to store search history.')
  }

  return (await response.json()) as SearchHistoryEntry
}

export const deleteHistoryEntry = async (id: number): Promise<void> => {
  const response = await fetch(`${HISTORY_ENDPOINT}/${id}`, {
    method: 'DELETE',
    headers: {
      Accept: 'application/json',
    },
  })

  if (!response.ok) {
    throw new Error('Unable to delete history entry.')
  }
}
