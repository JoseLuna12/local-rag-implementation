import { Database } from 'bun:sqlite'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import type { SearchHistoryEntry, SearchResult } from '../src/types/rag'

const HISTORY_LIMIT = 20
const currentDir = fileURLToPath(new URL('.', import.meta.url))
const dbPath = join(currentDir, '../history.sqlite')

const db = new Database(dbPath, { create: true })

db.run(`
  CREATE TABLE IF NOT EXISTS searches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    answer TEXT,
    results TEXT,
    created_at TEXT NOT NULL
  )
`)

const selectHistory = db.query<
  {
    id: number
    query: string
    answer: string
    results: string
    created_at: string
  },
  { $limit: number }
>(`
  SELECT id, query, answer, results, created_at
  FROM searches
  ORDER BY datetime(created_at) DESC
  LIMIT $limit
`)

const selectHistoryById = db.query<
  {
    id: number
    query: string
    answer: string
    results: string
    created_at: string
  },
  { $id: number }
>(`
  SELECT id, query, answer, results, created_at
  FROM searches
  WHERE id = $id
`)

const insertHistory = db.query<
  unknown,
  { $query: string; $answer: string; $results: string; $createdAt: string }
>(`
  INSERT INTO searches (query, answer, results, created_at)
  VALUES ($query, $answer, $results, $createdAt)
`)

const deleteHistoryStatement = db.query<unknown, { $id: number }>(`
  DELETE FROM searches
  WHERE id = $id
`)

const parseResults = (raw: string): SearchResult[] => {
  try {
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? (parsed as SearchResult[]) : []
  } catch {
    return []
  }
}

const serializeRow = (row: {
  id: number
  query: string
  answer: string
  results: string
  created_at: string
}): SearchHistoryEntry => ({
  id: row.id,
  query: row.query,
  answer: row.answer,
  results: parseResults(row.results || '[]'),
  createdAt: row.created_at,
})

export const getHistoryEntries = (limit = HISTORY_LIMIT): SearchHistoryEntry[] => {
  const rows = selectHistory.all({ $limit: limit })
  return rows.map(serializeRow)
}

export const addHistoryEntry = (payload: {
  query: string
  answer: string
  results: SearchResult[]
}): SearchHistoryEntry => {
  const createdAt = new Date().toISOString()
  const sanitizedResults = Array.isArray(payload.results) ? payload.results : []
  const result = insertHistory.run({
    $query: payload.query,
    $answer: payload.answer ?? '',
    $results: JSON.stringify(sanitizedResults),
    $createdAt: createdAt,
  })
  const id = Number((result as { lastInsertRowid?: number }).lastInsertRowid || 0)
  const row = selectHistoryById.get({ $id: id })
  if (!row) {
    throw new Error('Unable to persist history entry.')
  }
  return serializeRow(row)
}

export const deleteHistoryEntry = (id: number): boolean => {
  const result = deleteHistoryStatement.run({ $id: id })
  return Number((result as { changes?: number }).changes || 0) > 0
}

export const HISTORY_DB_PATH = dbPath
