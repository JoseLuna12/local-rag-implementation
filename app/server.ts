import { Elysia } from 'elysia'
import { staticPlugin } from '@elysiajs/static'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { addHistoryEntry, deleteHistoryEntry, getHistoryEntries } from './server/historyStore'
import type { SearchResult } from './src/types/rag'

const currentDir = fileURLToPath(new URL('.', import.meta.url))
const distDir = join(currentDir, 'dist')
const indexPath = join(distDir, 'index.html')
const port = Number(process.env.PORT || 4173)

console.log('Serving static files from:', distDir)
console.log('Index path:', indexPath)

type HistoryPayload = {
  query?: string
  answer?: string
  results?: SearchResult[]
}

new Elysia()
  .use(
    staticPlugin({
      assets: distDir,
      prefix: '/',
    }),
  )
  .get('/', () => Bun.file(indexPath)) // Explicitly serve index.html at root
  .get('/history', () => getHistoryEntries())
  .post('/history', ({ body, set }) => {
    const payload = (body ?? {}) as HistoryPayload
    if (!payload.query?.trim()) {
      set.status = 400
      return { detail: 'Query is required.' }
    }

    const entry = addHistoryEntry({
      query: payload.query.trim(),
      answer: typeof payload.answer === 'string' ? payload.answer : '',
      results: Array.isArray(payload.results) ? payload.results : [],
    })

    set.status = 201
    return entry
  })
  .delete('/history/:id', ({ params, set }) => {
    const idParam = params?.id
    const id = Number(idParam)
    if (!idParam || Number.isNaN(id)) {
      set.status = 400
      return { detail: 'A numeric id is required.' }
    }

    const removed = deleteHistoryEntry(id)
    if (!removed) {
      set.status = 404
      return { detail: 'History entry not found.' }
    }

    set.status = 204
    return null
  })
  .listen(port)

console.log(`UI listening on http://localhost:${port}`)
