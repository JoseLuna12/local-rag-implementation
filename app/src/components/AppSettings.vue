<template>
  <div class="settings">
    <button class="settings__toggle" type="button" @click="visible = !visible">
      ⚙️
    </button>

    <section v-if="visible" class="settings__panel">
      <header class="settings__header">
        <p>Preferences</p>
        <button class="settings__close" type="button" @click="visible = false">✕</button>
      </header>

      <div class="settings__field">
        <label>
          <span>Stream responses</span>
          <input
            type="checkbox"
            :checked="config.streamResponses"
            @change="config.setStreamResponses(($event.target as HTMLInputElement).checked)"
          />
        </label>
      </div>

      <div class="settings__field">
        <label for="results-input">Max sources</label>
        <input
          id="results-input"
          class="settings__number"
          type="number"
          :value="config.maxResults"
          min="1"
          max="10"
          @input="onMaxResults"
        />
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useConfigStore } from '@/stores/configStore'

const config = useConfigStore()
config.hydrate()

const visible = ref(false)

const onMaxResults = (event: Event) => {
  const value = Number((event.target as HTMLInputElement).value)
  config.setMaxResults(value)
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
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 999px;
  width: 3rem;
  height: 3rem;
  color: #f1f5f9;
  font-size: 1.2rem;
  cursor: pointer;
}

.settings__panel {
  margin-top: 1rem;
  background: rgba(15, 23, 42, 0.95);
  border-radius: 1rem;
  padding: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.08);
  width: 240px;
  color: #e2e8f0;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.6);
}

.settings__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.settings__close {
  background: transparent;
  border: none;
  color: inherit;
  cursor: pointer;
}

.settings__field {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 0.75rem;
}

.settings__number {
  width: 70px;
  border-radius: 0.5rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(30, 41, 59, 0.8);
  color: #f8fafc;
  padding: 0.3rem 0.45rem;
}
</style>
