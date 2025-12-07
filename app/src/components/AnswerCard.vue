<template>
  <div class="answer-card-container" :class="{ 'error-state': status === 'error', 'gap-state': status === 'gap' }">
    <!-- Ambient Intelligence Glow (Behind status) -->
    <div class="ambient-glow" :class="glowColorClass"></div>

    <div class="answer-card-header-zone">
      <!-- 1. Header Row: Status Badge (Minimal) -->
      <div class="answer-card-header">
        <!-- Minimal Status: Icon + Text only, no pill background -->
        <div class="status-minimal" :class="statusTextClass">
          <span class="status-icon">
             <!-- Sparkle Icon (SVG) -->
             <svg v-if="status === 'success'" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" class="w-3 h-3">
               <path fill-rule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clip-rule="evenodd" />
             </svg>
             <!-- Spinner Icon (SVG) for Loading -->
             <svg v-else-if="status === 'loading'" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3 h-3 animate-spin">
                <path stroke-linecap="round" stroke-linejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182m0-4.991v4.99" />
             </svg>
             <!-- Error Icon -->
             <svg v-else-if="status === 'error'" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="w-3 h-3">
               <path fill-rule="evenodd" d="M9.401 3.003c1.155-2 4.043-2 5.197 0l7.355 12.748c1.154 2-.29 4.5-2.599 4.5H4.645c-2.309 0-3.752-2.5-2.598-4.5L9.4 3.003zM12 8.25a.75.75 0 01.75.75v3.75a.75.75 0 01-1.5 0V9a.75.75 0 01.75-.75zm0 8.25a.75.75 0 100-1.5.75.75 0 000 1.5z" clip-rule="evenodd" />
             </svg>
             <!-- Data Gap Icon -->
             <svg v-else-if="status === 'gap'" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="w-3 h-3">
               <path fill-rule="evenodd" d="M12 2.25c-5.385 0-9.75 4.365-9.75 9.75s4.365 9.75 9.75 9.75 9.75-4.365 9.75-9.75S17.385 2.25 12 2.25zm.75 6.75a.75.75 0 10-1.5 0v1.5a.75.75 0 001.5 0V9zm0 4.5a.75.75 0 10-1.5 0v.75a.75.75 0 001.5 0V13.5z" clip-rule="evenodd" />
             </svg>
          </span>
          <span class="status-text">{{ humanizedStatus }}</span>
        </div>
        <div class="header-divider"></div>
        <div v-if="displayedSources.length" class="context-row">
          <a v-for="source in displayedSources" :key="source.url" 
             :href="source.url" 
             target="_blank" 
             rel="noopener noreferrer"
             class="context-card"
             :title="source.title">
             <span class="context-favicon">
                <!-- Generic Favicon Fallback (Globe) -->
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" class="w-3 h-3 grayscale">
                  <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-1.5 0a6.5 6.5 0 11-11-4.99 5.002 5.002 0 019.98.001z" clip-rule="evenodd" />
                </svg>
             </span>
             <span class="context-domain">{{ source.domain }}</span>
             <span v-if="source.publishedAt" class="context-date">{{ source.publishedAt }}</span>
          </a>
          <div v-if="extraSourcesCount > 0" class="context-card context-more">
            +{{ extraSourcesCount }} more
          </div>
        </div>
      </div>
    </div>

    <!-- 3. The Content (Body) -->
    <div class="answer-card-body">
       <div v-if="status === 'loading' && !answer" class="answer-card-skeleton">
         <div class="skeleton-line" style="width: 100%"></div>
         <div class="skeleton-line" style="width: 85%"></div>
         <div class="skeleton-line" style="width: 60%"></div>
       </div>
       
       <!-- Error State (Crimson Glass) -->
       <div v-else-if="status === 'error'" class="error-state-content">
         <div class="error-icon-wrapper">
           <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="w-8 h-8">
             <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
           </svg>
         </div>
         <h3 class="error-title">CONNECTION INTERRUPTED</h3>
         <p class="error-message">
           The local model stream was severed. Please verify your local runtime is active.
         </p>
         <button class="retry-button" @click="$emit('retry')">
           RE-INITIALIZE
         </button>
       </div>

       <div v-else-if="status === 'gap'" class="gap-card">
         <div class="gap-icon">
           <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" class="w-16 h-16">
             <path stroke-linecap="round" stroke-linejoin="round" d="M12 6.75a.75.75 0 00-.75.75v3.75a.75.75 0 001.5 0V7.5A.75.75 0 0012 6.75zM12 15.75h.008v.008H12v-.008z" />
             <circle cx="12" cy="12" r="9" opacity="0.25" />
           </svg>
         </div>
         <div class="gap-headline">NO INTELLIGENCE ACQUIRED</div>
         <p class="gap-subtext">
           Search completed but returned zero verifiable signals. The topic may be too narrow or phrasing too strict.
         </p>
         <div class="gap-actions">
           <button class="gap-button" @click="$emit('rephrase')">REPHRASE QUERY</button>
           <button class="gap-button secondary" @click="$emit('deep-scan')">FORCE DEEP SCAN</button>
         </div>
       </div>

<div v-else-if="isShortAnswer" class="stat-card">
  <div class="stat-card-text markdown-body" v-html="shortAnswerRendered" @click="handleCitationClick"></div>
</div>

<div
  v-else
  class="answer-card-text markdown-body"
  :class="{ 'streaming': isStreaming }"
  v-html="renderedAnswer"
  @click="handleCitationClick"
></div>
    </div>

    <!-- 4. The Footer (Ghost Telemetry) -->
    <div v-if="showTelemetry" class="answer-card-footer ghost-telemetry">
       <!-- Left side empty as per directive -->
       <div class="footer-left"></div>
       
       <div class="footer-right">
          <div class="metric-item">
             <!-- Lightning Icon -->
             <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" class="w-3 h-3">
               <path fill-rule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clip-rule="evenodd" />
             </svg>
             <span>{{ timeTaken }}s</span>
          </div>
          <div class="metric-item">
             <!-- Document Icon -->
             <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" class="w-3 h-3">
                <path fill-rule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clip-rule="evenodd" />
             </svg>
             <span>{{ tokenCount }} tokens</span>
          </div>
       </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { SearchStatus, SourceLink, TokenUsage, StatusPayload } from '@/types/rag'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{
  status: SearchStatus
  answer: string
  sources: SourceLink[]
  usage: TokenUsage | null
  pipelineStatus?: StatusPayload | null
  errorMessage?: string | null
}>()

defineEmits<{
  'focus-source': [index: number]
  retry: []
  'suggested-query': [query: string]
  rephrase: []
  'deep-scan': []
}>()

const renderedAnswer = computed(() => renderMarkdown(props.answer, props.sources))

const isShortAnswer = computed(() => props.answer.length > 0 && props.answer.length < 150);

const shortAnswerText = computed(() => {
  // Strip leading bullets or markdown list markers for single-line answers
  return props.answer.trim().replace(/^(\*|-|•)\s+/, '')
})

const shortAnswerRendered = computed(() => renderMarkdown(shortAnswerText.value, props.sources))

const handleCitationClick = (event: MouseEvent) => {
  const target = event.target as HTMLElement | null
  if (!target) return
  const jewel = target.closest('.citation-jewel') as HTMLElement | null
  if (!jewel) return
  const indexAttr = jewel.getAttribute('data-source-index')
  if (!indexAttr) return
  const parsed = Number.parseInt(indexAttr, 10)
  if (!Number.isFinite(parsed)) return
  emit('focus-source', parsed)
}

// --- Computed Logic for Status ---

const isStreaming = computed(() => props.status === 'loading')

// Text Color Classes (Minimal Badge)
const statusTextClass = computed(() => {
  if (props.status === 'success') return 'text-emerald-400'
  if (props.status === 'error') return 'text-red-400'
  if (props.status === 'gap') return 'text-amber-300'
  if (props.status === 'success' && props.answer.toLowerCase().includes('insufficient data')) return 'text-amber-300'
  
  const phase = props.pipelineStatus?.phase || 'searching'
  switch (phase) {
    case 'searching': return 'text-cyan-400'
    case 'reading': return 'text-amber-400'
    case 'summarizing': return 'text-purple-400'
    case 'generating': return 'text-emerald-400'
    default: return 'text-slate-400'
  }
})

// Ambient Glow Color
const glowColorClass = computed(() => {
  if (props.status === 'success') return 'glow-emerald'
  if (props.status === 'error') return 'glow-red'
  if (props.status === 'gap') return 'glow-amber'
  if (props.status === 'success' && props.answer.toLowerCase().includes('insufficient data')) return 'glow-amber'
  
  const phase = props.pipelineStatus?.phase || 'searching'
  switch (phase) {
    case 'searching': return 'glow-cyan'
    case 'reading': return 'glow-amber'
    case 'summarizing': return 'glow-purple'
    case 'generating': return 'glow-emerald'
    default: return 'glow-slate'
  }
})

// Natural Language Status
const humanizedStatus = computed(() => {
  const lowered = props.answer.toLowerCase()
  if (props.status === 'success' && lowered.includes('insufficient data')) {
    return 'DATA GAP'
  }
  if (props.status === 'success') return 'Answer Ready'
  if (props.status === 'error') return 'System Failure'
  if (props.status === 'gap') return 'DATA GAP'

  const phase = props.pipelineStatus?.phase || 'searching'
  switch (phase) {
    case 'searching': return 'Searching Web...'
    case 'reading': return 'Reading Sources...'
    case 'summarizing': return 'Summarizing Content...'
    case 'generating': return 'Generating Answer...'
    default: return 'Initializing...'
  }
})

// --- Sources Display Logic ---
interface DisplaySource extends SourceLink {
  index: number;
  domain: string;
}

const getDomain = (url: string) => {
  try {
    return new URL(url).hostname.replace(/^www\./, '')
  } catch {
    return 'Source'
  }
}

const displayedSources = computed<DisplaySource[]>(() => {
  if (!props.sources || props.sources.length === 0) return [];
  return props.sources.slice(0, 4).map((source, idx) => ({
    ...source,
    index: idx + 1,
    domain: getDomain(source.url)
  }));
});

const extraSourcesCount = computed(() => {
  if (!props.sources) return 0;
  return Math.max(0, props.sources.length - 4);
});


// --- Telemetry ---

const showTelemetry = computed(() => props.status === 'success' && !!props.usage)

const timeTaken = computed(() => {
  if (props.usage?.generation_time) {
    return props.usage.generation_time.toFixed(1)
  }
  return '0.0'
})

const tokenCount = computed(() => {
  if (!props.usage) return '0'
  const total = (props.usage.prompt_eval_count || 0) + (props.usage.eval_count || 0)
  if (total > 1000) {
      return (total / 1000).toFixed(1) + 'k'
  }
  return total.toString()
})
</script>

<style scoped>
/* Container: Stealth Luxury (Cinematic Lighting) */
.answer-card-container {
  position: relative;
  border-radius: 0.75rem; /* rounded-xl */
  
  /* Top-Light Border Technique */
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  border-left: 1px solid rgba(255, 255, 255, 0.05);
  border-right: 1px solid rgba(255, 255, 255, 0.05);
  
  background-color: rgba(10, 10, 10, 0.6); /* Deep dark glass */
  backdrop-filter: blur(20px); 
  overflow: hidden;
  transition: all 0.5s ease;
  box-shadow: 0 10px 40px -10px rgba(0, 0, 0, 0.5);
  font-family: 'Inter', sans-serif;
}

/* Top-left sheen */
.answer-card-container::before {
  content: '';
  position: absolute;
  top: -30px;
  left: -30px;
  width: 200px;
  height: 200px;
  background: radial-gradient(circle at 20% 20%, rgba(255, 255, 255, 0.08), transparent 60%);
  filter: blur(18px);
  pointer-events: none;
  z-index: 0;
}

/* Reactor glow behind header */
.answer-card-container::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 60%;
  height: 160px;
  background: radial-gradient(circle at 15% 20%, rgba(34, 211, 238, 0.04), transparent 60%);
  filter: blur(20px);
  pointer-events: none;
  z-index: 0;
}

/* Ambient Intelligence Glow */
.ambient-glow {
  position: absolute;
  top: -50px;
  left: -50px;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.05; /* Very subtle (3-5%) */
  pointer-events: none;
  z-index: 0;
  transition: background-color 1s ease;
}

.glow-emerald { background-color: #34d399; }
.glow-cyan { background-color: #22d3ee; }
.glow-amber { background-color: #fbbf24; }
.glow-purple { background-color: #a78bfa; }
.glow-red { background-color: #f87171; }
.glow-slate { background-color: #94a3b8; }
.gap-state { border-color: rgba(251, 191, 36, 0.18); }


/* 1. Header: Minimal Status (No Pill) */
.answer-card-header {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: auto 1px 1fr;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
}

.answer-card-header-zone {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.03), transparent);
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  position: relative;
  z-index: 1;
}

.status-minimal {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.8rem; /* Slightly larger than tiny */
  font-weight: 500;
  transition: color 0.3s ease;
}

.status-icon {
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-divider {
  width: 1px;
  height: 32px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.08), rgba(255, 255, 255, 0.02));
}

.w-3 { width: 0.8rem; }
.h-3 { height: 0.8rem; }
.animate-spin { animation: spin 1s linear infinite; }

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Utility Classes for Colors */
.text-emerald-400 { color: #34d399; }
.text-cyan-400 { color: #22d3ee; }
.text-amber-400 { color: #fbbf24; }
.text-purple-400 { color: #a78bfa; }
.text-red-400 { color: #f87171; }
.text-slate-400 { color: #94a3b8; }


/* 2. Context Row: Ghost Glass Cards */
.context-row {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1.5rem 1rem;
  flex-wrap: wrap;
}

.context-card {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  padding: 0.25rem 0.5rem;
  border-radius: 0.375rem;
  /* Lower opacity border */
  border: 1px solid rgba(255, 255, 255, 0.05);
  background-color: transparent; 
  color: #94a3b8; /* slate-400 */
  font-size: 0.75rem;
  text-decoration: none;
  transition: all 0.2s ease;
}

.context-card:hover {
  background-color: rgba(255, 255, 255, 0.05);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e2e8f0; /* brighter on hover */
}

/* Grayscale Favicon */
.context-favicon {
  opacity: 0.6;
  display: flex;
}
.grayscale { filter: grayscale(100%); }
.context-card:hover .grayscale { filter: grayscale(0%); transition: filter 0.2s; }

.context-domain {
  white-space: nowrap;
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.context-date {
  white-space: nowrap;
  font-size: 0.7rem;
  color: #cbd5e1;
  opacity: 0.8;
}

.context-more {
  cursor: default;
  border-color: transparent;
}

/* 3. Content Body (Luminance Hierarchy) */
.answer-card-body {
  position: relative;
  z-index: 1;
  padding: 0 1.5rem 1rem 1.5rem;
}

.answer-card-text {
  color: #cbd5e1; /* text-slate-300 (Default Paragraph) */
  font-size: 1rem;
  line-height: 1.7;
}

/* Hierarchy: First paragraph brighter */
:deep(.markdown-body p:first-of-type) {
  color: #f1f5f9; /* text-slate-100/white */
  font-weight: 500;
  font-size: 1.05rem;
}

/* Skeleton */
.answer-card-skeleton {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding-top: 0.5rem;
}

.skeleton-line {
  height: 1rem;
  background-color: rgba(255, 255, 255, 0.05);
  border-radius: 0.25rem;
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

.answer-card-error {
  color: #f87171;
  padding-top: 1rem;
}

/* 4. Footer: Ghost Telemetry */
.answer-card-footer {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 1.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  background: rgba(0, 0, 0, 0.2);
  opacity: 0.35;
  transition: opacity 0.5s ease, background 0.5s ease;
}

.answer-card-footer:hover {
  opacity: 1;
}

.footer-right {
  display: flex;
  gap: 1rem;
}

.metric-item {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.65rem; /* Tiny */
  color: #64748b; /* slate-500 */
  font-family: 'JetBrains Mono', monospace; /* Tech feel for numbers */
  letter-spacing: 0.05em;
}

/* Error State Styles */
.error-state {
  border-color: rgba(244, 63, 94, 0.2); /* rose-500/20 */
  background-color: rgba(76, 5, 25, 0.3); /* rose-950/30 */
  box-shadow: 0 0 40px -10px rgba(244, 63, 94, 0.15);
}

.error-state-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 2rem 1rem;
  animation: fadeIn 0.5s ease-out;
}

.error-icon-wrapper {
  color: #f43f5e; /* rose-500 */
  filter: drop-shadow(0 0 8px rgba(244, 63, 94, 0.4));
  margin-bottom: 1rem;
}

.error-title {
  color: #fb7185; /* rose-400 */
  font-weight: 500;
  letter-spacing: 0.05em;
  margin: 0 0 0.5rem 0;
  font-size: 1.1rem;
  text-transform: uppercase;
}

.error-message {
  color: #94a3b8; /* slate-400 */
  font-size: 0.9rem;
  max-width: 400px;
  margin: 0 0 2rem 0;
  line-height: 1.5;
}

.retry-button {
  background: transparent;
  border: 1px solid rgba(244, 63, 94, 0.3); /* rose-500/30 */
  color: #fb7185; /* rose-400 */
  font-size: 0.75rem; /* text-xs */
  text-transform: uppercase;
  letter-spacing: 0.15em; /* tracking-widest */
  padding: 0.75rem 2rem;
  border-radius: 9999px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.retry-button:hover {
  background-color: rgba(244, 63, 94, 0.1); /* rose-500/10 */
  border-color: rgba(244, 63, 94, 0.5);
  box-shadow: 0 0 15px -3px rgba(244, 63, 94, 0.2);
}

/* Gap State */
.gap-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 2.25rem 1.5rem 2.5rem;
  gap: 0.75rem;
  color: #e2e8f0;
}

.gap-icon {
  color: #fbbf24;
  opacity: 0.7;
}

.gap-headline {
  font-weight: 600;
  letter-spacing: 0.05em;
  font-size: 1rem;
}

.gap-subtext {
  color: #94a3b8;
  font-size: 0.9rem;
  max-width: 460px;
  line-height: 1.5;
}

.gap-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.5rem;
  flex-wrap: wrap;
  justify-content: center;
}

.gap-button {
  background: rgba(251, 191, 36, 0.12);
  border: 1px solid rgba(251, 191, 36, 0.35);
  color: #fbbf24;
  font-size: 0.75rem;
  letter-spacing: 0.12em;
  padding: 0.65rem 1.4rem;
  border-radius: 9999px;
  text-transform: uppercase;
  cursor: pointer;
  transition: all 0.2s ease;
}

.gap-button.secondary {
  background: rgba(148, 163, 184, 0.12);
  border-color: rgba(148, 163, 184, 0.4);
  color: #cbd5e1;
}

.gap-button:hover {
  box-shadow: 0 0 20px -6px rgba(251, 191, 36, 0.4);
  transform: translateY(-1px);
}

.gap-button.secondary:hover {
  box-shadow: 0 0 20px -6px rgba(148, 163, 184, 0.35);
}

/* Markdown Overrides */
:deep(.markdown-body p) {
  margin-bottom: 1rem;
}
:deep(.markdown-body h1), :deep(.markdown-body h2), :deep(.markdown-body h3) {
  color: #22d3ee; /* accent */
  font-weight: 600;
  margin-top: 1.5rem;
  margin-bottom: 0.5rem;
}
:deep(.markdown-body p) {
  color: #cbd5e1;
  line-height: 1.7;
}
:deep(.markdown-body strong), :deep(.markdown-body b) {
  color: #f8fafc;
  font-weight: 700;
}
:deep(.markdown-body ul), :deep(.markdown-body ol) {
  padding-left: 1.25rem;
  margin-bottom: 1rem;
  color: #cbd5e1;
}
:deep(.markdown-body a) {
  color: #22d3ee; /* Cyan accent link */
  text-decoration: none;
  border-bottom: 1px solid rgba(34, 211, 238, 0.2);
  transition: border-color 0.2s;
}
:deep(.markdown-body a:hover) {
  border-bottom-color: #22d3ee;
}
:deep(.citation) {
  color: #94a3b8;
  font-size: 0.7rem;
  vertical-align: super;
  margin-left: 2px;
  text-decoration: none;
  opacity: 0.8;
}
:deep(.citation-jewel) {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: rgba(34, 211, 238, 0.12);
  color: #22d3ee;
  padding: 0.1em 0.35em;
  border-radius: 9999px;
  font-size: 0.65em;
  line-height: 1;
  vertical-align: super;
  position: relative;
  top: -0.1em;
  text-decoration: none;
  cursor: pointer;
  transition: background 0.2s ease, color 0.2s ease, box-shadow 0.2s ease;
}
:deep(.citation-jewel:hover) {
  background: rgba(34, 211, 238, 0.2);
  box-shadow: 0 0 0 1px rgba(34, 211, 238, 0.25);
}
:deep(.citation-jewel + .citation-jewel) {
  margin-left: 0.25em;
}
:deep(.citation-jewel.unverified) {
  background: rgba(251, 191, 36, 0.12);
  color: #fbbf24;
}

/* Tables: tighten alignment and add zebra rows */
:deep(.markdown-body table) {
  width: 100%;
  border-collapse: collapse;
  margin: 1rem 0;
}
:deep(.markdown-body th),
:deep(.markdown-body td) {
  padding: 0.65rem 0.75rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}
:deep(.markdown-body tr:nth-child(even) td) {
  background-color: rgba(255, 255, 255, 0.02);
}
:deep(.markdown-body td:first-child),
:deep(.markdown-body th:first-child) {
  color: #22d3ee;
  font-weight: 600;
}

/* Stat Card Styles */
.stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 2rem 1rem;
  text-align: center;
}

.stat-card-text {
  font-size: 1.5rem; /* ~24px */
  font-weight: bold;
  color: #22d3ee; /* text-cyan-400 */
  line-height: 1.4;
  margin-bottom: 1.5rem;
}
:deep(.stat-card-text p) {
  margin: 0;
  color: #22d3ee;
}
:deep(.stat-card-text strong),
:deep(.stat-card-text b) {
  color: #f8fafc;
}

/* Follow-up Chips */
.follow-up-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  justify-content: center;
  margin-top: 1rem;
}

.follow-up-chip {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 9999px; /* rounded-full */
  padding: 0.5rem 1rem;
  font-size: 0.875rem; /* text-sm */
  color: #94a3b8; /* slate-400 */
  cursor: pointer;
  transition: all 0.2s ease;
}

.follow-up-chip:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  color: #e2e8f0;
}

/* Cursor */
.answer-card-text.streaming > :last-child::after {
  content: '▋';
  display: inline-block;
  animation: blink 1s step-start infinite;
  color: #34d399;
  margin-left: 4px;
  vertical-align: middle;
}
</style>
