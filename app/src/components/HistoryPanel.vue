<template>
  <aside class="history">
    <!-- Section Label (The Breath) -->
    <div class="history__label">RECENT INTELLIGENCE</div>

    <div v-if="!history.length" class="history__empty">
      <p>No recent investigations.</p>
    </div>

    <div v-else class="history__content">
      <div v-for="(group, label) in groupedHistory" :key="label" class="history__group">
        <!-- Group labels hidden on mobile if we use the main section label, but let's keep them subtle -->
        <h3 class="history__group-label">{{ label }}</h3>
        <ul class="history__list">
          <li
            v-for="entry in group"
            :key="entry.id"
            class="history__item"
            @click="$emit('select', entry)"
          >
            <span class="history__item-content">
              <span class="history__icon">🔍</span>
              <p class="history__question">{{ entry.query }}</p>
            </span>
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
  height: 100%;
  display: flex;
  flex-direction: column;
  color: #e2e8f0;
}

.history__label {
  font-size: 10px;
  color: #475569; /* text-slate-600 */
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  padding-left: 0.25rem; /* pl-1 */
  margin-top: 1rem; /* mt-4 */
  margin-bottom: 0.5rem; /* mb-2 */
}

.history__content {
  flex: 1;
  overflow-y: auto;
  padding-right: 0.5rem;
  scrollbar-width: thin;
  scrollbar-color: rgba(148, 163, 184, 0.2) transparent;
}

.history__group {
  margin-bottom: 1.5rem;
}

.history__group-label {
  font-size: 0.65rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: rgba(148, 163, 184, 0.3);
  margin-bottom: 0.5rem;
  padding-left: 0.5rem;
}

.history__list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
}

.history__item {
  position: relative;
  overflow: hidden;
  padding: 0.75rem 0; /* py-3 */
  cursor: pointer;
  transition: all 0.2s ease;
  background: transparent;
  border: none;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05); /* Hairline separator */
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1rem;
}

.history__item:last-child {
  border-bottom: none;
}

.history__item:hover {
  background: transparent;
}

.history__item-content {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  overflow: hidden; /* Ensure text truncation works */
}

.history__icon {
  font-size: 0.75rem;
  opacity: 0.5;
  transition: opacity 0.2s ease;
}

.history__item:hover .history__icon {
  opacity: 0.8;
}

.history__question {
  font-size: 0.875rem; /* text-sm */
  color: #cbd5e1; /* text-slate-300 */
  margin: 0;
  line-height: 1.4;
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis; /* Truncate to 1 line */
  transition: color 0.2s ease;
}

.history__item:hover .history__question {
  color: #f1f5f9; /* text-slate-100 */
}

.history__time {
  font-size: 0.625rem; /* text-[10px] */
  color: #475569; /* text-slate-600 */
  font-family: 'JetBrains Mono', monospace;
  white-space: nowrap;
  transition: color 0.2s ease;
}

.history__item:hover .history__time {
  color: #64748b; /* text-slate-500 */
}

.history__empty {
  color: rgba(148, 163, 184, 0.4);
  font-size: 0.9rem;
  text-align: center;
  margin-top: 2rem;
}
</style>