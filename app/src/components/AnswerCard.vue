<template>
  <div class="answer-card-container">
    <!-- Ambient Intelligence Glow (Behind status) -->
    <div class="ambient-glow" :class="glowColorClass"></div>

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
           <svg v-else xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" class="w-3 h-3 animate-spin">
              <path stroke-linecap="round" stroke-linejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182m0-4.991v4.99" />
           </svg>
        </span>
        <span class="status-text">{{ humanizedStatus }}</span>
      </div>
    </div>

    <!-- 2. Context Row: Mini-Cards (Sources) -->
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
      </a>
      <div v-if="extraSourcesCount > 0" class="context-card context-more">
        +{{ extraSourcesCount }} more
      </div>
    </div>

    <!-- 3. The Content (Body) -->
    <div class="answer-card-body">
       <div v-if="status === 'loading' && !answer" class="answer-card-skeleton">
         <div class="skeleton-line" style="width: 100%"></div>
         <div class="skeleton-line" style="width: 85%"></div>
         <div class="skeleton-line" style="width: 60%"></div>
       </div>
       
       <p v-else-if="status === 'error'" class="answer-card-error">
         {{ errorMessage }}
       </p>

       <div
         v-else
         class="answer-card-text markdown-body"
         :class="{ 'streaming': isStreaming }"
         v-html="renderedAnswer"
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
}>()

const renderedAnswer = computed(() => renderMarkdown(props.answer))

// --- Computed Logic for Status ---

const isStreaming = computed(() => props.status === 'loading')

// Text Color Classes (Minimal Badge)
const statusTextClass = computed(() => {
  if (props.status === 'success') return 'text-emerald-400'
  if (props.status === 'error') return 'text-red-400'
  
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
  if (props.status === 'success') return 'Answer Ready'
  if (props.status === 'error') return 'System Failure'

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

const showTelemetry = computed(() => !!props.usage || props.status === 'success')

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
  border-top: 1px solid rgba(255, 255, 255, 0.15);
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


/* 1. Header: Minimal Status (No Pill) */
.answer-card-header {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 1.5rem 0.5rem 1.5rem;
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
  padding: 0.5rem 1.5rem;
  margin-bottom: 1rem;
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
  /* Removed border-top for cleaner look, or keep extremely subtle */
  /* border-top: 1px solid rgba(255, 255, 255, 0.02); */
  
  /* Ghost Effect */
  opacity: 0.3;
  transition: opacity 0.5s ease;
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

/* Markdown Overrides */
:deep(.markdown-body p) {
  margin-bottom: 1rem;
}
:deep(.markdown-body h1), :deep(.markdown-body h2), :deep(.markdown-body h3) {
  color: #fff;
  font-weight: 600;
  margin-top: 1.5rem;
  margin-bottom: 0.5rem;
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
