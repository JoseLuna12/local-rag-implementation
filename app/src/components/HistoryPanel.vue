<template>
  <aside class="history">
    <header class="history__header">
      <p class="history__title">Investigation Log</p>
      <button class="history__clear" type="button" @click="$emit('refresh-history')" title="Refresh History">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M23 4v6h-6"></path>
          <path d="M1 20v-6h6"></path>
          <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path>
        </svg>
      </button>
    </header>

    <div v-if="!history.length" class="history__empty">
      <p>No recent investigations.</p>
    </div>

    <div v-else class="history__content">
      <div v-for="(group, label) in groupedHistory" :key="label" class="history__group">
        <h3 class="history__group-label">{{ label }}</h3>
        <ul class="history__list">
          <li
            v-for="entry in group"
            :key="entry.id"
            class="history__item"
            @click="$emit('select', entry)"
          >
            <p class="history__question">{{ entry.query }}</p>
            <p class="history__time">{{ formatTime(entry.createdAt) }}</p>
          </li>
        </ul>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { SearchHistoryEntry } from '@/types/rag'

const props = defineProps<{
  history: SearchHistoryEntry[]
}>()

defineEmits<{
  select: [entry: SearchHistoryEntry]
  'refresh-history': []
}>()

const groupedHistory = computed(() => {
  const groups: Record<string, SearchHistoryEntry[]> = {
    'Today': [],
    'Yesterday': [],
    'Last 7 Days': [],
    'Older': []
  }

  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)
  const lastWeek = new Date(today)
  lastWeek.setDate(lastWeek.getDate() - 7)

  for (const entry of props.history) {
    const date = new Date(entry.createdAt)
    const dateStr = new Date(date.getFullYear(), date.getMonth(), date.getDate())

    if (dateStr.getTime() === today.getTime()) {
      groups['Today'].push(entry)
    } else if (dateStr.getTime() === yesterday.getTime()) {
      groups['Yesterday'].push(entry)
    } else if (dateStr > lastWeek) {
      groups['Last 7 Days'].push(entry)
    } else {
      groups['Older'].push(entry)
    }
  }

  // Filter out empty groups
  return Object.fromEntries(
    Object.entries(groups).filter(([_, entries]) => entries.length > 0)
  )
})

const formatTime = (isoDate: string) => {
  const date = new Date(isoDate)
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
.history {
  /* Dock Style - Background removed here as parent handles position/border, 
     but we can add inner padding/style if needed.
     Design says "Smoked Glass" for cards, but this is a sidebar/drawer.
     Let's keep it transparent or subtle as it sits on the layout background. */
  height: 100%;
  display: flex;
  flex-direction: column;
  color: #e2e8f0;
}

.history__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
  padding-right: 1rem;
}

.history__title {
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  font-size: 0.75rem;
  color: rgba(148, 163, 184, 0.6);
}

.history__clear {
  border: none;
  background: transparent;
  color: rgba(148, 163, 184, 0.6);
  cursor: pointer;
  transition: color 0.2s;
  padding: 0.25rem;
}

.history__clear:hover {
  color: #06B6D4;
}

.history__content {
  flex: 1;
  overflow-y: auto;
  padding-right: 0.5rem;
  /* Scrollbar styling */
  scrollbar-width: thin;
  scrollbar-color: rgba(148, 163, 184, 0.2) transparent;
}

.history__group {
  margin-bottom: 2rem;
}

.history__group-label {
  font-size: 0.7rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: rgba(148, 163, 184, 0.4);
  margin-bottom: 0.75rem;
  padding-left: 0.5rem;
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
  padding: 0.75rem 1rem;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid transparent;
  /* Subtle glass for items */
  background: rgba(255, 255, 255, 0.02);
}

.history__item:hover {
  background: rgba(255, 255, 255, 0.05);
  border-color: rgba(255, 255, 255, 0.05);
  transform: translateX(2px);
}

.history__question {
  font-size: 0.9rem;
  color: #f1f5f9;
  margin-bottom: 0.25rem;
  line-height: 1.4;
  /* Truncate long queries */
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.history__time {
  font-size: 0.75rem;
  color: rgba(148, 163, 184, 0.5);
  font-family: 'JetBrains Mono', monospace;
}

.history__empty {
  color: rgba(148, 163, 184, 0.4);
  font-size: 0.9rem;
  text-align: center;
  margin-top: 2rem;
}
</style>
