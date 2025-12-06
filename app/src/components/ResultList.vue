<template>
  <section class="results">
    <header class="results__header">
      <p class="results__title">Web results</p>
      <p class="results__subtitle">The AI answer is based on these pages.</p>
    </header>

    <div v-if="status === 'loading'" class="results__skeleton">
      <div v-for="n in 4" :key="n" class="results__pulse"></div>
    </div>

    <div v-else-if="!results.length && (status === 'success' || status === 'gap')" class="results__empty">
      <p>No web results found. Try broadening your search query.</p>
    </div>

    <ol v-else class="results__list">
      <li
        v-for="result in results"
        :key="result.id"
        :id="`result-${result.id}`"
        class="results__item"
        :class="{ 'results__item--active': result.id === activeResultId }"
      >
        <a class="results__link" :href="result.url" target="_blank" rel="noreferrer">
          <div class="results__meta">
            <div class="results__favicon-wrapper">
              <!-- Fallback globe icon -->
              <span class="results__favicon-fallback">🌐</span>
            </div>
            <span class="results__domain">{{ getDomain(result.url) }}</span>
          </div>
          
          <h3 class="results__item-title">{{ result.title }}</h3>
          <p v-if="safeSnippet(result.snippet)" class="results__snippet">{{ safeSnippet(result.snippet) }}</p>
        </a>
      </li>
    </ol>
  </section>
</template>

<script setup lang="ts">
import type { SearchResult, SearchStatus } from '@/types/rag'

defineProps<{
  results: SearchResult[]
  status: SearchStatus
  activeResultId: number | null
}>()

const getDomain = (url: string) => {
  try {
    return new URL(url).hostname.replace(/^www\./, '')
  } catch {
    return url
  }
}

const junkPhrases = [
  'jump to content',
  'skip to content',
  'enable javascript',
  'cookie policy',
  'privacy policy',
  'menu',
  'search',
  'ie 11 is not supported',
]

const safeSnippet = (snippet: string) => {
  if (!snippet) return ''
  
  let cleaned = snippet
    .replace(/!\[.*?\]/g, '')
    .replace(/<img.*?>/g, '')
    .replace(/\[\.\.\.\]/g, '')
    .replace(/https?:\/\/\S+/g, '')
    .replace(/\s\s+/g, ' ')
    .trim()

  const lowered = cleaned.toLowerCase()
  const isJunk = junkPhrases.some((phrase) => lowered.includes(phrase))
  if (isJunk || cleaned.length < 50) return ''

  return cleaned
}
</script>

<style scoped>
.results__header {
  margin-bottom: 1.5rem;
}

.results__title {
  font-size: 0.85rem;
  font-weight: 600;
  color: rgba(148, 163, 184, 0.6);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.results__subtitle {
  color: rgba(148, 163, 184, 0.4);
  font-size: 0.85rem;
  margin-top: 0.25rem;
}

.results__list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  gap: 0.75rem;
  grid-template-columns: 1fr;
}

@media (min-width: 768px) {
  .results__list {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.results__item {
  padding: 0.85rem 0.5rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  transition: background 0.2s ease, transform 0.2s ease;
}

.results__item:last-child {
  border-bottom: 0;
}

.results__item:hover {
  background: rgba(255, 255, 255, 0.02);
  transform: translateY(-1px);
}

.results__item--active {
  background: rgba(34, 211, 238, 0.05);
  border-bottom-color: rgba(34, 211, 238, 0.25);
}

.results__link {
  text-decoration: none;
  color: inherit;
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.results__meta {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.65rem;
  color: #22d3ee;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  font-family: 'JetBrains Mono', monospace;
  font-weight: 600;
}

.results__favicon-fallback {
  filter: grayscale(1) brightness(0.8);
  opacity: 0.5;
  font-size: 0.85rem;
}

.results__domain {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.results__item-title {
  margin: 0;
  font-size: 0.95rem;
  font-weight: 600;
  color: #f8fafc;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.results__snippet {
  color: #94a3b8;
  font-size: 0.8rem;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin: 0;
  opacity: 0.8;
}

.results__skeleton {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.results__pulse {
  height: 100px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.03); /* Darker skeleton */
  animation: pulse 1.5s ease infinite;
}

.results__empty {
  padding: 2rem;
  text-align: center;
  color: rgba(148, 163, 184, 0.6);
  border: 1px dashed rgba(148, 163, 184, 0.2);
  border-radius: 12px;
}

@keyframes pulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 1; }
}
</style>
