<template>
  <div class="search-container">
    <form
      class="search-bar"
      :class="{
        'search-bar--docked': docked,
        'search-bar--thinking': busy,
        'search-bar--active': focused || modelValue
      }"
      @submit.prevent="emitSubmit"
    >
      <div class="search-bar__glass"></div>
      
      <input
        ref="inputRef"
        :value="modelValue"
        type="text"
        class="search-bar__input"
        @input="onInput"
        @focus="setFocus(true)"
        @blur="setFocus(false)"
      />
      
      <div
        class="search-bar__placeholder"
        :class="{
          'search-bar__placeholder--float': focused || hasValue,
          'search-bar__placeholder--hidden': hasValue
        }"
      >
        Enter intelligence directive...
      </div>

      <!-- Right Controls: Intelligence Stamp + Send Button -->
      <div class="search-bar__controls">
        <span
          class="intelligence-badge"
          :title="`Optimizer: ${modelConfig.optimizerModel} | Summarizer: ${modelConfig.summarizerModel} | Host: ${modelConfig.ollamaHost}`"
        >
          {{ modelConfig.primaryModel }}
        </span>

        <button
          type="submit"
          :disabled="busy || !modelValue.trim()"
          class="search-bar__submit"
          aria-label="Send"
        >
          <svg v-if="!busy" class="icon-send" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 12h14M12 5l7 7-7 7"></path>
          </svg>
          <div v-else class="search-bar__spinner"></div>
        </button>
      </div>

      <ul
        v-if="shouldShowSuggestions"
        class="search-bar__suggestions"
        role="listbox"
      >
        <li
          v-for="suggestion in suggestions"
          :key="suggestion"
          class="search-bar__suggestion"
          @mousedown.prevent="applySuggestion(suggestion)"
        >
          {{ suggestion }}
        </li>
      </ul>
    </form>

    <!-- Ignition Pills -->
    <div v-if="!docked" class="ignition-pills">
      <button type="button" class="ignition-pill" @click="applySuggestion('Market Trends')">
        <span class="pill-icon">📈</span> Market Trends
      </button>
      <button type="button" class="ignition-pill" @click="applySuggestion('Code Audit')">
        <span class="pill-icon">💻</span> Code Audit
      </button>
      <button type="button" class="ignition-pill" @click="applySuggestion('Global News')">
        <span class="pill-icon">🌍</span> Global News
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useModelConfigStore } from '@/stores/modelConfigStore'

const props = defineProps<{
  modelValue: string
  suggestions: string[]
  placeholder?: string
  busy?: boolean
  docked?: boolean
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
  submit: []
}>()

const inputRef = ref<HTMLInputElement | null>(null)
const focused = ref(false)

const modelConfig = useModelConfigStore()

const hasValue = computed(() => props.modelValue.trim().length > 0)

const shouldShowSuggestions = computed(() => {
  return (
    focused.value &&
    props.suggestions.length > 0 &&
    props.modelValue.trim().length > 0
  )
})

const onInput = (event: Event) => {
  const target = event.target as HTMLInputElement
  emit('update:modelValue', target.value)
}

const emitSubmit = () => {
  if (props.modelValue.trim()) {
    emit('submit')
  }
}

const applySuggestion = (value: string) => {
  emit('update:modelValue', value)
  emit('submit')
}

const setFocus = (state: boolean) => {
  focused.value = state
}

const blurInput = () => {
  inputRef.value?.blur()
}

const focusInput = () => {
  inputRef.value?.focus()
}

onMounted(() => {
  if (inputRef.value) {
    inputRef.value.focus()
  }
})

defineExpose({
  blurInput,
  focusInput
})
</script>

<style scoped>
.search-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

.search-bar {
  position: relative;
  width: min(640px, 90vw);
  display: flex;
  align-items: center;
  padding: 0;
  border-radius: 12px;
  background: rgba(15, 23, 42, 0.5); /* slate-900/50 */
  backdrop-filter: blur(12px);
  border: 1px solid #334155; /* slate-700 */
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  z-index: 20;
}

.search-bar--docked {
  width: min(760px, 90vw);
  margin: 0 auto;
}

/* Glow Effect on Active/Typing - Beefed Up */
.search-bar--active {
  border-color: rgba(6, 182, 212, 0.5); /* Stronger Cyan border */
  box-shadow: 0 0 30px -5px rgba(34, 211, 238, 0.15), inset 0 0 20px -10px rgba(34, 211, 238, 0.1);
}

/* Thinking State Pulse */
.search-bar--thinking {
  animation: borderPulse 2s infinite;
}

@keyframes borderPulse {
  0% { border-color: rgba(6, 182, 212, 0.3); box-shadow: 0 0 0 0 rgba(6, 182, 212, 0.2); }
  50% { border-color: rgba(6, 182, 212, 0.6); box-shadow: 0 0 10px 2px rgba(6, 182, 212, 0.1); }
  100% { border-color: rgba(6, 182, 212, 0.3); box-shadow: 0 0 0 0 rgba(6, 182, 212, 0.2); }
}

.search-bar__input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 1.1rem;
  background: transparent;
  color: #e2e8f0; /* slate-200 */
  caret-color: #22d3ee; /* Cyan cursor */
  padding: 0.75rem 1rem;
  padding-right: 140px; /* Space for right controls */
  z-index: 2;
  font-family: inherit;
  height: 3.5rem;
}

.search-bar__placeholder {
  position: absolute;
  left: 1rem;
  top: 50%;
  transform: translateY(-50%);
  color: #64748b; /* slate-500 */
  pointer-events: none;
  transition: all 0.3s ease;
  font-size: 1.1rem;
  z-index: 1;
}

.search-bar__placeholder--float {
  top: 0.5rem;
  transform: translateY(0);
  font-size: 0.7rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: rgba(6, 182, 212, 0.8); /* Cyan */
}

.search-bar__placeholder--hidden {
  opacity: 0;
  transform: translateY(-40%);
}

/* Right Controls Container */
.search-bar__controls {
  position: absolute;
  right: 0.5rem;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  gap: 0.75rem;
  z-index: 3;
}

/* Intelligence Stamp (Badge) */
.intelligence-badge {
  font-family: 'JetBrains Mono', monospace; /* Fallback to monospace if not available */
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #64748b; /* slate-500 */
  background: rgba(0, 0, 0, 0.2);
  border: 1px solid rgba(51, 65, 85, 0.5); /* slate-700/50 */
  padding: 2px 8px;
  border-radius: 4px;
  user-select: none;
  cursor: help;
}

/* Send Button */
.search-bar__submit {
  border: none;
  background: transparent;
  padding: 0.5rem;
  border-radius: 8px;
  color: #22d3ee; /* cyan-400 */
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background-color 0.2s, color 0.2s;
}

.search-bar__submit:hover:not(:disabled) {
  background-color: rgba(6, 182, 212, 0.1); /* cyan-500/10 */
  color: #67e8f9; /* cyan-300 */
}

.search-bar__submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  filter: grayscale(100%);
}

.icon-send {
  width: 1.25rem;
  height: 1.25rem;
}

.search-bar__spinner {
  width: 1.2rem;
  height: 1.2rem;
  border: 2px solid rgba(6, 182, 212, 0.3);
  border-top-color: #06B6D4;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Suggestions Dropdown */
.search-bar__suggestions {
  position: absolute;
  top: calc(100% + 0.5rem);
  left: 0;
  right: 0;
  list-style: none;
  margin: 0;
  padding: 0.5rem;
  background: rgba(20, 25, 35, 0.9); /* Smoked Glass */
  backdrop-filter: blur(12px);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
  z-index: 10;
}

.search-bar__suggestion {
  padding: 0.75rem 1rem;
  border-radius: 8px;
  color: #e2e8f0;
  cursor: pointer;
  transition: background 0.15s ease;
  font-size: 0.95rem;
}

.search-bar__suggestion:hover {
  background: rgba(255, 255, 255, 0.05);
  color: #06B6D4;
}

/* Ignition Pills */
.ignition-pills {
  display: flex;
  justify-content: center;
  gap: 0.5rem;
  margin-top: 1rem;
  animation: fadeIn 0.5s ease-out forwards;
  width: 100%;
  overflow-x: auto; /* Enable horizontal scroll */
  padding-bottom: 0.5rem; /* Space for scrollbar if visible, or touch area */
  -webkit-overflow-scrolling: touch; /* Smooth scroll on iOS */
  scrollbar-width: none; /* Firefox */
}

.ignition-pills::-webkit-scrollbar {
  display: none; /* Chrome/Safari */
}

.ignition-pill {
  flex: 0 0 auto; /* Prevent shrinking */
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 9999px;
  padding: 0.4rem 1rem;
  font-size: 0.75rem;
  color: #94a3b8; /* slate-400 */
  cursor: pointer;
  transition: all 0.2s ease;
}

.ignition-pill:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #e2e8f0;
  transform: translateY(-1px);
}

.pill-icon {
  opacity: 0.7;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
