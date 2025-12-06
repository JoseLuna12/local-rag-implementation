<template>
  <div class="settings">
    <button ref="toggleRef" class="settings__toggle" type="button" @click="toggleVisibility">
      ⚙️
    </button>

    <transition name="settings-fade">
      <div v-if="visible" class="settings__overlay" @click="close" />
    </transition>

    <transition name="settings-slide">
      <section v-if="visible" ref="panelRef" class="settings__panel">
        <header class="settings__header">
          <p>CONFIGURATION</p>
          <button class="settings__close" type="button" @click="close">✕</button>
        </header>

        <div class="settings__field">
          <div class="settings__label">
            <span class="settings__eyebrow">MODE</span>
            <strong>Real-time Synthesis</strong>
          </div>
          <button
            class="settings__switch"
            :class="{ 'settings__switch--on': config.streamResponses }"
            type="button"
            role="switch"
            :aria-checked="config.streamResponses"
            @click="toggleStreaming"
          >
            <span class="settings__switch-thumb" />
          </button>
        </div>

        <div class="settings__field">
          <div class="settings__label">
            <span class="settings__eyebrow">PROCESSING</span>
            <strong>Summarize Content</strong>
          </div>
          <button
            class="settings__switch"
            :class="{ 'settings__switch--on': config.summarizeEnabled }"
            type="button"
            role="switch"
            :aria-checked="config.summarizeEnabled"
            @click="toggleSummarize"
          >
            <span class="settings__switch-thumb" />
          </button>
        </div>

        <div class="settings__field">
          <div class="settings__label">
            <span class="settings__eyebrow">INTEL RANGE</span>
            <strong>Evidence Depth</strong>
          </div>
          <div class="settings__stepper">
            <button
              class="stepper__btn"
              type="button"
              :disabled="config.maxResults <= MIN_RESULTS"
              @click="decrementResults"
            >
              −
            </button>
            <span class="stepper__value">{{ config.maxResults }}</span>
            <button
              class="stepper__btn"
              type="button"
              :disabled="config.maxResults >= MAX_RESULTS"
              @click="incrementResults"
            >
              +
            </button>
          </div>
        </div>
      </section>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { useConfigStore } from '@/stores/configStore'

const config = useConfigStore()
config.hydrate()

const visible = ref(false)
const panelRef = ref<HTMLElement | null>(null)
const toggleRef = ref<HTMLButtonElement | null>(null)
const MIN_RESULTS = 1
const MAX_RESULTS = 10

const close = () => {
  visible.value = false
}

const toggleVisibility = () => {
  visible.value = !visible.value
}

const handleClickOutside = (event: MouseEvent) => {
  if (!visible.value) return
  const target = event.target as Node
  if (panelRef.value?.contains(target) || toggleRef.value?.contains(target)) {
    return
  }
  close()
}

onMounted(() => {
  document.addEventListener('mousedown', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('mousedown', handleClickOutside)
})

const toggleStreaming = () => {
  config.setStreamResponses(!config.streamResponses)
}

const toggleSummarize = () => {
  config.setSummarizeEnabled(!config.summarizeEnabled)
}

const incrementResults = () => {
  const next = Math.min(MAX_RESULTS, config.maxResults + 1)
  config.setMaxResults(next)
}

const decrementResults = () => {
  const next = Math.max(MIN_RESULTS, config.maxResults - 1)
  config.setMaxResults(next)
}
</script>

<style scoped>
.settings {
  position: fixed;
  top: 1.5rem;
  right: 1.5rem;
  z-index: 50;
}

.settings__toggle {
  background: transparent;
  border: none;
  width: auto;
  height: auto;
  color: #475569; /* text-slate-600 */
  font-size: 1.5rem; /* Ensure icon size is reasonable */
  cursor: pointer;
  transition: color 0.2s ease;
  padding: 0; /* Remove padding */
  display: flex; /* Ensure centering if icon is smaller than clickable area */
  align-items: center;
  justify-content: center;
}

.settings__toggle:hover {
  color: #f8fafc; /* text-slate-50 */
}

.settings__overlay {
  position: fixed;
  inset: 0;
  background: rgba(2, 6, 23, 0.4);
  backdrop-filter: blur(2px);
}

.settings__panel {
  margin-top: 1rem;
  background: rgba(11, 15, 25, 0.9);
  backdrop-filter: blur(24px);
  border-radius: 12px;
  padding: 1.5rem;
  border: 1px solid rgba(56, 189, 248, 0.2);
  width: 280px;
  color: #e2e8f0;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
  position: absolute;
  top: 120%;
  right: 0;
}

.settings__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  font-size: 0.75rem;
  letter-spacing: 0.2em;
  color: #94a3b8;
}

.settings__close {
  background: transparent;
  border: none;
  color: #94a3b8;
  cursor: pointer;
  transition: color 0.2s ease;
}

.settings__close:hover {
  color: #22d3ee;
}

.settings__field {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  margin-top: 1.25rem;
}

.settings__label {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
}

.settings__label strong {
  font-size: 0.95rem;
  color: #f8fafc;
}

.settings__eyebrow {
  font-size: 0.65rem;
  text-transform: uppercase;
  letter-spacing: 0.2em;
  color: #38bdf8;
}

.settings__switch {
  width: 56px;
  height: 30px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.15);
  background: #334155;
  position: relative;
  padding: 3px;
  cursor: pointer;
  transition: background 0.2s ease, border-color 0.2s ease;
}

.settings__switch--on {
  background: #06b6d4;
  border-color: rgba(6, 182, 212, 0.6);
}

.settings__switch-thumb {
  position: absolute;
  top: 3px;
  bottom: 3px;
  left: 3px;
  width: 24px;
  border-radius: 999px;
  background: #0f172a;
  transition: transform 0.2s ease;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.4);
}

.settings__switch--on .settings__switch-thumb {
  transform: translateX(26px);
  background: #ecfeff;
}

.settings__stepper {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.3rem;
  border-radius: 0.6rem;
  background: rgba(255, 255, 255, 0.05);
}

.stepper__btn {
  width: 32px;
  height: 32px;
  border-radius: 0.5rem;
  border: none;
  background: transparent;
  color: #94a3b8;
  font-size: 1.2rem;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease;
}

.stepper__btn:hover:not(:disabled) {
  background: rgba(6, 182, 212, 0.2);
  color: #22d3ee;
}

.stepper__btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.stepper__value {
  min-width: 2rem;
  text-align: center;
  font-family: 'JetBrains Mono', 'SFMono-Regular', Consolas, monospace;
  color: #22d3ee;
  font-size: 1.1rem;
}

.settings-fade-enter-active,
.settings-fade-leave-active {
  transition: opacity 0.2s ease;
}

.settings-fade-enter-from,
.settings-fade-leave-to {
  opacity: 0;
}

.settings-slide-enter-active,
.settings-slide-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.settings-slide-enter-from,
.settings-slide-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}
</style>
