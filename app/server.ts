import { Elysia } from 'elysia'
import { staticPlugin } from '@elysiajs/static'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
const currentDir = fileURLToPath(new URL('.', import.meta.url))
const distDir = join(currentDir, 'dist')
const indexPath = join(distDir, 'index.html')
const port = Number(process.env.PORT || 4173)
const RAG_API_BASE = process.env.RAG_API_URL || 'http://localhost:8000'

console.log('Serving static files from:', distDir)
console.log('Index path:', indexPath)
console.log('Proxying API requests to:', RAG_API_BASE)

// Startup Health Check
const checkBackendHealth = async () => {
  try {
    console.log(`Testing connectivity to backend at ${RAG_API_BASE}/health...`)
    const resp = await fetch(`${RAG_API_BASE}/health`)
    if (resp.ok) {
      console.log('✅ Backend connection established!')
    } else {
      console.warn(`⚠️ Backend returned status ${resp.status}`)
    }
  } catch (e) {
    console.error(`❌ Could not connect to backend at ${RAG_API_BASE}:`, e)
  }
}

// Run check lightly delayed to allow services to settle
setTimeout(checkBackendHealth, 1000)

new Elysia()
  .use(
    staticPlugin({
      assets: distDir,
      prefix: '/',
    }),
  )
  // Proxy API requests to the Python backend
  .all('/api/*', async ({ request }) => {
    const url = new URL(request.url)
    const path = url.pathname.replace('/api', '')
    const target = `${RAG_API_BASE}${path}${url.search}`
    
    const originHeaders = new Headers(request.headers)
    originHeaders.delete('host')
    originHeaders.delete('connection')

    // Debug log for every proxy request
    console.log(`Proxy: ${request.method} ${path} -> ${target}`)

    try {
      const response = await fetch(target, {
        method: request.method,
        headers: originHeaders,
        body: request.body,
        redirect: 'follow'
      })

      return new Response(response.body, {
        status: response.status,
        headers: response.headers
      })
    } catch (error) {
      console.error(`❌ Proxy error for ${target}:`, error)
      return new Response(JSON.stringify({
        error: 'Bad Gateway',
        message: `Could not reach backend at ${RAG_API_BASE}`,
        details: String(error)
      }), { 
        status: 502,
        headers: { 'Content-Type': 'application/json' }
      })
    }
  })
  .get('/', () => Bun.file(indexPath)) // Explicitly serve index.html at root
  .listen(port)

console.log(`UI listening on http://localhost:${port}`)
