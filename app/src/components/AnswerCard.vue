<template>
  <section class="answer-card" :class="cardClass">
    <!-- Sources Moved to Top -->
    <div v-if="sources.length" class="answer-card__sources-container">
      <div class="answer-card__sources">
        <button
          v-for="(source, index) in sources"
          :key="source.url"
          class="answer-card__pill"
          type="button"
          @click="$emit('focus-source', index + 1)"
          :title="source.title"
        >
          <span class="answer-card__pill-index">[{{ index + 1 }}]</span>
          <span class="answer-card__pill-domain">{{ getDomain(source.url) }}</span>
        </button>
      </div>
    </div>

    <header class="answer-card__header">
      <p class="answer-card__label">Synthesized answer</p>
      <span v-if="usage?.generation_time" class="answer-card__time">
        {{ Math.round(usage.generation_time) }}s
      </span>
    </header>

    <div v-if="status === 'loading' && !answer" class="answer-card__skeleton">
      <div class="answer-card__pulse" v-for="n in 4" :key="n"></div>
    </div>

    <p v-else-if="status === 'error'" class="answer-card__error">
      {{ errorMessage }}
    </p>

    <div
      v-else
      class="answer-card__text markdown-body"
      v-html="renderedAnswer"
    ></div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { SearchStatus, SourceLink, TokenUsage } from '@/types/rag'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{
  status: SearchStatus
  answer: string
  sources: SourceLink[]
  usage: TokenUsage | null
  errorMessage?: string | null
}>()

defineEmits<{
  'focus-source': [index: number]
}>()

const renderedAnswer = computed(() => renderMarkdown(props.answer))

const cardClass = computed(() => ({
  'answer-card--loading': props.status === 'loading',
  'answer-card--error': props.status === 'error',
}))

const getDomain = (url: string) => {
  try {
    return new URL(url).hostname.replace(/^www\./, '')
  } catch {
    return 'Source'
  }
}
</script>

<style scoped>
.answer-card {
  border-radius: 12px; /* Rounded corners */
  padding: 2.5rem;
  /* Smoked Glass */
  background: rgba(20, 25, 35, 0.7);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 30px 60px rgba(0, 0, 0, 0.5);
  color: #e2e8f0;
  position: relative;
  overflow: hidden;
}

.answer-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 4px;
  background: linear-gradient(90deg, #06B6D4, transparent); /* Cyan accent line */
  opacity: 0.8;
}

.answer-card__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  margin-top: 1.5rem; /* Space after sources */
}

.answer-card__label {
  text-transform: uppercase;
  letter-spacing: 0.2em;
  font-size: 0.75rem;
  color: rgba(148, 163, 184, 0.6);
  font-weight: 600;
}

.answer-card__time {
  font-size: 0.85rem;
  color: rgba(148, 163, 184, 0.6);
  font-family: 'JetBrains Mono', monospace;
}

.answer-card__text {
  font-size: 1.1rem;
  line-height: 1.7; /* Increased line-height */
  color: #f1f5f9;
}

.answer-card__skeleton {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.answer-card__pulse {
  height: 1rem;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.03); /* Darker skeleton */
  animation: pulse 1.5s ease infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 1; }
}

.answer-card__error {
  color: #fecdd3;
  font-size: 1rem;
}

/* Sources Carousel */
.answer-card__sources-container {
  margin-bottom: 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  padding-bottom: 1rem;
  overflow: hidden;
}

.answer-card__sources {
  display: flex;
  gap: 0.5rem;
  overflow-x: auto;
  padding-bottom: 0.5rem;
  scrollbar-width: thin;
  scrollbar-color: rgba(148, 163, 184, 0.2) transparent;
}

.answer-card__pill {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px; /* Chip style */
  padding: 0.4rem 0.8rem;
  font-size: 0.8rem;
  background: rgba(255, 255, 255, 0.02);
  color: rgba(148, 163, 184, 0.8);
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: 'JetBrains Mono', monospace;
  max-width: 220px;
}

.answer-card__pill:hover {
  background: rgba(6, 182, 212, 0.1);
  border-color: rgba(6, 182, 212, 0.3);
  color: #06B6D4;
}

.answer-card__pill-index {
  font-weight: 700;
  color: #06B6D4; /* Cyan */
}

.answer-card__pill-domain {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Markdown Styles */
:deep(.markdown-body p) {
  margin-bottom: 1.5em;
}

:deep(.markdown-body ul), :deep(.markdown-body ol) {
  margin-bottom: 1.5em;
  padding-left: 1.5em;
  color: rgba(226, 232, 240, 0.9);
}

:deep(.markdown-body li) {
  margin-bottom: 0.5em;
}

:deep(.markdown-body h1), :deep(.markdown-body h2), :deep(.markdown-body h3) {
  color: #fff;
  margin-top: 2.5rem; /* Increased top margin */
  margin-bottom: 1rem;
  font-weight: 600;
  line-height: 1.3;
  letter-spacing: -0.02em;
}

:deep(.markdown-body a) {
  color: #06B6D4; /* Cyan */
  text-decoration: none;
  border-bottom: 1px solid rgba(6, 182, 212, 0.3);
  transition: border-color 0.2s;
}

:deep(.markdown-body a:hover) {
  border-bottom-color: #06B6D4;
}

/* Citations in text */
:deep(.citation) {
  color: #06B6D4;
  font-size: 0.75em;
  vertical-align: super;
  margin-left: 2px;
  cursor: pointer;
  opacity: 0.8;
  text-decoration: none;
}
</style>
