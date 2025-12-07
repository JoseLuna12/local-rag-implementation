import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { fetchModelConfig } from '@/services/ragClient' // Re-using the existing fetch function
import type { ModelConfig } from '@/types/rag' // Re-using the existing type

export const useModelConfigStore = defineStore('modelConfig', () => {
  const config = ref<ModelConfig | null>(null)
  const loading = ref(true)
  const error = ref<string | null>(null)

  const primaryModel = computed(() => {
    if (loading.value) return 'DETECTING...'
    if (error.value || !config.value) return 'OFFLINE'
    return config.value.primaryModel
  })
  const optimizerModel = computed(() => {
    if (loading.value) return 'DETECTING...'
    if (error.value || !config.value) return 'OFFLINE'
    return config.value.optimizerModel
  })
  const summarizerModel = computed(() => {
    if (loading.value) return 'DETECTING...'
    if (error.value || !config.value) return 'OFFLINE'
    return config.value.summarizerModel
  })

  const ollamaHost = computed(() => {
    if (loading.value) return 'DETECTING...'
    if (error.value || !config.value) return 'OFFLINE'
    const host = config.value.ollamaHost
    if (!host) return 'OFFLINE' // Fallback if host is empty but no error
    try {
      const url = new URL(host)
      return url.host
    } catch {
      return host
    }
  })

  const loadConfig = async () => {
    loading.value = true
    error.value = null
    try {
      config.value = await fetchModelConfig()
    } catch (err) {
      error.value =
        err instanceof Error ? err.message : 'Unable to load model configuration.'
      console.error('Failed to load model config:', err)
    } finally {
      loading.value = false
    }
  }

  // Fetch config on store initialization
  loadConfig()

  return {
    config,
    loading,
    error,
    primaryModel,
    optimizerModel,
    summarizerModel,
    ollamaHost,
    loadConfig, // Expose for potential refresh
  }
})
