<template>
  <form
    class="search-bar"
    :class="{ 'search-bar--docked': docked, 'search-bar--loading': busy }"
    @submit.prevent="emitSubmit"
  >
    <input
      ref="inputRef"
      :value="modelValue"
      type="text"
      :placeholder="placeholder"
      class="search-bar__input"
      @input="onInput"
      @focus="setFocus(true)"
      @blur="setFocus(false)"
    />
    <button class="search-bar__submit" type="submit" :disabled="busy">
      <span>Search</span>
    </button>
    <span v-if="busy" class="search-bar__spinner" aria-hidden="true"></span>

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
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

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
  emit('submit')
}

const applySuggestion = (value: string) => {
  emit('update:modelValue', value)
  emit('submit')
}

const setFocus = (state: boolean) => {
  focused.value = state
}

onMounted(() => {
  if (inputRef.value) {
    inputRef.value.focus()
  }
})
</script>

<style scoped>
.search-bar {
  position: relative;
  width: min(640px, 90vw);
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.45rem;
  border-radius: 999px;
  background: rgba(12, 17, 28, 0.9);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.1),
    0 25px 45px rgba(15, 23, 42, 0.35);
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: width 0.4s ease, transform 0.4s ease;
}

.search-bar--docked {
  width: min(900px, 70vw);
  margin: 0 auto;
}

.search-bar__input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 1.1rem;
  background: transparent;
  color: #f8fafc;
  padding: 0.9rem 1.25rem 0.9rem 1.5rem;
}

.search-bar__input::placeholder {
  color: rgba(148, 163, 184, 0.9);
}

.search-bar__submit {
  border: none;
  border-radius: 999px;
  padding: 0.7rem 1.5rem;
  background: linear-gradient(120deg, #16a34a, #22d3ee);
  color: #0f172a;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease, opacity 0.2s ease;
}

.search-bar__submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.search-bar__submit:not(:disabled):hover {
  transform: translateY(-1px);
}

.search-bar__spinner {
  position: absolute;
  right: 120px;
  height: 1.5rem;
  width: 1.5rem;
  border: 2px solid rgba(148, 163, 184, 0.6);
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.search-bar__suggestions {
  position: absolute;
  top: calc(100% + 0.4rem);
  left: 0;
  right: 0;
  list-style: none;
  margin: 0;
  padding: 0.5rem;
  background: rgba(15, 23, 42, 0.95);
  border-radius: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.05);
  box-shadow: 0 14px 35px rgba(15, 23, 42, 0.35);
  z-index: 10;
}

.search-bar__suggestion {
  padding: 0.55rem 0.85rem;
  border-radius: 0.75rem;
  color: #e2e8f0;
  cursor: pointer;
  transition: background 0.15s ease;
}

.search-bar__suggestion:hover {
  background: rgba(148, 163, 184, 0.18);
}

@media (max-width: 768px) {
  .search-bar,
  .search-bar--docked {
    width: 100%;
  }

  .search-bar__submit {
    padding: 0.6rem 1rem;
  }
}
</style>
