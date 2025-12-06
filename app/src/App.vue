<template>
  <div class="page" :class="{ 'page--active': hasSearched }">
    <AppSettings />
    <header class="hero" :class="{ 'hero--docked': hasSearched }">
      <SearchBar
        ref="searchBarRef"
        v-model="query"
        :busy="search.isLoading"
        :docked="hasSearched"
        :suggestions="suggestions"
        :placeholder="placeholder"
        @submit="runSearch"
      />
      <p v-if="!hasSearched" class="hero__copy">
        Search the web privately. All processing happens on your machine.
      </p>

      <!-- Ghost History (Zero State) -->
      <div v-if="!hasSearched && search.history.length" class="ghost-history">
        <button
          v-for="entry in search.history.slice(0, 3)"
          :key="entry.id"
          class="ghost-history__item"
          @click="runHistorySearch(entry.query)"
        >
          <span class="ghost-history__icon">↩</span> {{ entry.query.toLowerCase() }}
        </button>
      </div>

    </header>

    <section
      v-if="hasSearched"
      class="layout"
      :class="{ 'layout--loading': search.isLoading }"
    >
      <div class="layout__primary">
        <AnswerCard
          :status="search.status"
          :answer="search.answer"
          :sources="search.sources"
          :usage="search.usage"
          :pipeline-status="search.pipelineStatus"
          :error-message="search.error"
          @focus-source="focusSource"
          @retry="runSearch"
          @rephrase="focusSearchInput"
          @deep-scan="forceDeepScan"
        />

        <hr class="layout__divider" />

        <ResultList
          :results="search.results"
          :status="search.status"
          :active-result-id="search.activeResultId"
        />
      </div>

      <HistoryPanel
        class="layout__history"
        :history="search.history"
        @select="handleHistorySelect"
        @refresh-history="search.refreshHistory"
        @delete-entry="search.deleteHistoryEntry"
      />
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import SearchBar from '@/components/SearchBar.vue'
import AnswerCard from '@/components/AnswerCard.vue'
import ResultList from '@/components/ResultList.vue'
import HistoryPanel from '@/components/HistoryPanel.vue'
import AppSettings from '@/components/AppSettings.vue'
import { useSearchStore } from '@/stores/searchStore'
import { useConfigStore } from '@/stores/configStore'
import type { SearchHistoryEntry } from '@/types/rag'

const searchBarRef = ref<InstanceType<typeof SearchBar> | null>(null)

const search = useSearchStore()
const config = useConfigStore()

const query = ref('')
const placeholder = 'Type a question and press Enter…'

onMounted(async () => {
  config.hydrate()
  await search.bootstrap()
})

const hasSearched = computed(() => search.status !== 'idle')

const suggestions = computed(() => {
  if (!config.suggestionsEnabled) return []
  return search.suggestions(query.value)
})

const runSearch = () => {
  if (!query.value.trim()) return
  search.runSearch(query.value.trim())
  searchBarRef.value?.blurInput()
}

const runHistorySearch = (q: string) => {
  query.value = q
  runSearch()
}

const focusSource = (id: number) => {
  search.setActiveResult(id)
  const element = document.getElementById(`result-${id}`)
  if (element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

const handleHistorySelect = (entry: SearchHistoryEntry) => {
  query.value = entry.query
  search.recall(entry)
}

const focusSearchInput = () => {
  query.value = query.value || search.lastQuery
  searchBarRef.value?.focusInput()
}

const forceDeepScan = () => {
  const activeQuery = query.value || search.lastQuery
  if (activeQuery) {
    search.runSearch(activeQuery)
  }
}
</script>
