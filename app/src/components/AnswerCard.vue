<template>
  <section class="answer-card" :class="cardClass">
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

    <div v-if="sources.length" class="answer-card__sources">
      <button
        v-for="(source, index) in sources"
        :key="source.url"
        class="answer-card__pill"
        type="button"
        @click="$emit('focus-source', index + 1)"
      >
        [{{ index + 1 }}] {{ source.title || 'Source' }}
      </button>
    </div>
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
</script>

<style scoped>
.answer-card {
  border-radius: 1.5rem;
  padding: 2rem;
  background: linear-gradient(180deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.7) 100%);
  border-left: 4px solid #16a34a;
  box-shadow: 0 30px 60px rgba(15, 23, 42, 0.35);
  backdrop-filter: blur(12px);
  color: #e2e8f0;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.answer-card__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.answer-card__label {
  text-transform: uppercase;
  letter-spacing: 0.2em;
  font-size: 0.75rem;
  color: rgba(148, 163, 184, 0.9);
}

.answer-card__time {
  font-size: 0.85rem;
  color: rgba(148, 163, 184, 0.9);
  font-family: 'JetBrains Mono', 'Fira Code', 'Roboto Mono', monospace;
}

.answer-card__text {
  font-size: 1.1rem;
  line-height: 1.8;
  color: #f1f5f9;
}

.answer-card__skeleton {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.answer-card__pulse {
  height: 1rem;
  border-radius: 0.5rem;
  background: linear-gradient(
    90deg,
    rgba(148, 163, 184, 0.15),
    rgba(148, 163, 184, 0.35),
    rgba(148, 163, 184, 0.15)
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

.answer-card__error {
  color: #fecdd3;
  font-size: 1rem;
}

.answer-card__sources {
  margin-top: 1.5rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.answer-card__pill {
  border: 1px solid #2dd4bf;
  border-radius: 999px;
  padding: 0.4rem 0.9rem;
  font-size: 0.9rem;
  background: transparent;
  color: #2dd4bf;
  cursor: pointer;
  transition: background 0.2s ease;
  font-family: 'JetBrains Mono', 'Fira Code', 'Roboto Mono', monospace;
}

.answer-card__pill:hover {
  background: rgba(45, 212, 191, 0.1);
}

/* Markdown Styles */
:deep(.markdown-body p) {
  margin-bottom: 1em;
}

:deep(.markdown-body ul), :deep(.markdown-body ol) {
  margin-bottom: 1em;
  padding-left: 1.5em;
}

:deep(.markdown-body li) {
  margin-bottom: 0.5em;
}

:deep(.markdown-body h1), :deep(.markdown-body h2), :deep(.markdown-body h3) {
  color: #fff;
  margin-top: 2em;
  margin-bottom: 0.5em;
  font-weight: 600;
}

:deep(.markdown-body h1) { font-size: 1.5em; }
:deep(.markdown-body h2) { font-size: 1.3em; }
:deep(.markdown-body h3) { font-size: 1.1em; }

:deep(.markdown-body a) {
  color: #5eead4;
  text-decoration: underline;
  text-underline-offset: 2px;
}

:deep(.markdown-body code) {
  background: rgba(255, 255, 255, 0.1);
  padding: 0.2em 0.4em;
  border-radius: 4px;
  font-size: 0.9em;
  font-family: monospace;
}

:deep(.markdown-body pre) {
  background: rgba(15, 23, 42, 0.5);
  padding: 1em;
  border-radius: 0.5em;
  overflow-x: auto;
  margin-bottom: 1em;
}

:deep(.markdown-body pre code) {
  background: transparent;
  padding: 0;
  color: #e2e8f0;
}

:deep(.markdown-body blockquote) {
  border-left: 4px solid rgba(148, 163, 184, 0.5);
  padding-left: 1em;
  margin-left: 0;
  color: rgba(226, 232, 240, 0.8);
}
</style>
