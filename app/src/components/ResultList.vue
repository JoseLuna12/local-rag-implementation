<template>
  <section class="results">
    <header class="results__header">
      <p class="results__title">Web results</p>
      <p class="results__subtitle">The AI answer is based on these pages.</p>
    </header>

    <div v-if="status === 'loading'" class="results__skeleton">
      <div v-for="n in 4" :key="n" class="results__pulse"></div>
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
          <span class="results__index">{{ result.id }}.</span>
          <div>
            <p class="results__item-title">{{ result.title }}</p>
            <p class="results__url">{{ result.url }}</p>
            <p class="results__snippet">{{ cleanSnippet(result.snippet) }}</p>
          </div>
        </a>
      </li>
    </ol>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { SearchResult, SearchStatus } from '@/types/rag'

const props = defineProps<{
  results: SearchResult[]
  status: SearchStatus
  activeResultId: number | null
}>()

const cleanSnippet = (snippet: string) => {
  let cleaned = snippet.replace(/!\[Image\]/g, '').replace(/Skip to content/g, '').trim()
  // Remove multiple spaces that might result from stripping
  cleaned = cleaned.replace(/\s\s+/g, ' ')
  return cleaned
}
</script>

<style scoped>
.results__header {
  margin-bottom: 1rem;
}

.results__title {
  font-size: 1rem;
  font-weight: 600;
  color: #e2e8f0;
}

.results__subtitle {
  color: rgba(148, 163, 184, 0.8);
  font-size: 0.9rem;
}

.results__list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.results__item {
  border-radius: 1rem;
  padding: 1rem 1.25rem;
  transition: background 0.2s ease;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: linear-gradient(180deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.7) 100%);
}

.results__item:hover {
  background: rgba(148, 163, 184, 0.1);
}

.results__item--active {
  background: rgba(125, 211, 252, 0.12);
  border: 1px solid rgba(125, 211, 252, 0.3);
}

.results__link {
  text-decoration: none;
  color: inherit;
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 1rem;
}

.results__index {
  font-weight: 600;
  color: #38bdf8;
  font-size: 1.25rem;
}

.results__item-title {
  font-size: 1.1rem;
  color: #38bdf8;
  margin-bottom: 0.35rem;
}

.results__url {
  font-size: 0.85rem;
  color: rgba(148, 163, 184, 0.9);
  margin-bottom: 0.45rem;
  word-break: break-all;
}

.results__snippet {
  color: #94a3b8;
  font-size: 0.9rem;
  line-height: 1.5;
  max-width: 75ch;
}

.results__skeleton {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.results__pulse {
  height: 3.5rem;
  border-radius: 1rem;
  background: linear-gradient(
    90deg,
    rgba(148, 163, 184, 0.12),
    rgba(148, 163, 184, 0.4),
    rgba(148, 163, 184, 0.12)
  );
  background-size: 200% 100%;
  animation: pulse 1.4s ease infinite;
}

@keyframes pulse {
  from {
    background-position: 200% 0;
  }
  to {
    background-position: -200% 0;
  }
}
</style>
