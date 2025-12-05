<template>
  <aside class="history">
    <header class="history__header">
      <p class="history__title">History</p>
      <button class="history__clear" type="button" @click="$emit('refresh-history')">
        Refresh
      </button>
    </header>

    <p v-if="!history.length" class="history__empty">
      Searches will appear here once you start exploring.
    </p>

    <ul v-else class="history__list">
      <li v-for="entry in history" :key="entry.id" class="history__item">
        <button class="history__content" type="button" @click="$emit('select', entry)">
          <p class="history__question">{{ entry.query }}</p>
          <p class="history__time">{{ formatTime(entry.createdAt) }}</p>
        </button>
        <button
          class="history__delete"
          type="button"
          aria-label="Delete history entry"
          @click.stop="$emit('delete-entry', entry.id)"
        >
          ✕
        </button>
      </li>
    </ul>
  </aside>
</template>

<script setup lang="ts">
import type { SearchHistoryEntry } from '@/types/rag'

defineProps<{
  history: SearchHistoryEntry[]
}>()

defineEmits<{
  select: [entry: SearchHistoryEntry]
  'refresh-history': []
  'delete-entry': [id: number]
}>()

const formatTime = (isoDate: string) => {
  const date = new Date(isoDate)
  return date.toLocaleString(undefined, {
    hour: '2-digit',
    minute: '2-digit',
    month: 'short',
    day: 'numeric',
  })
}
</script>

<style scoped>
.history {
  background: rgba(15, 23, 42, 0.6);
  border-radius: 1.25rem;
  padding: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.04);
  max-height: 100%;
  overflow: auto;
}

.history__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.5rem;
  color: #e2e8f0;
}

.history__title {
  font-weight: 600;
}

.history__clear {
  border: none;
  background: transparent;
  color: rgba(148, 163, 184, 0.9);
  cursor: pointer;
  font-size: 0.85rem;
}

.history__list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.history__item {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 0.5rem;
}

.history__content {
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: linear-gradient(180deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.7) 100%);
  border-radius: 0.8rem;
  padding: 0.6rem 0.75rem;
  cursor: pointer;
  transition: background 0.2s ease;
  width: 100%;
  text-align: left;
  color: inherit;
}

.history__content:hover {
  background: rgba(148, 163, 184, 0.1);
}

.history__question {
  font-size: 0.95rem;
  color: #f1f5f9;
  margin-bottom: 0.2rem;
}

.history__time {
  font-size: 0.8rem;
  color: rgba(148, 163, 184, 0.8);
}

.history__empty {
  color: rgba(148, 163, 184, 0.8);
  font-size: 0.9rem;
}

.history__delete {
  border: none;
  background: rgba(30, 41, 59, 0.8);
  color: rgba(226, 232, 240, 0.9);
  border-radius: 999px;
  width: 2rem;
  height: 2rem;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease;
}

.history__delete:hover {
  background: rgba(248, 113, 113, 0.25);
  color: #fecaca;
}

@media (max-width: 1024px) {
  .history {
    width: 100%;
  }
}
</style>
