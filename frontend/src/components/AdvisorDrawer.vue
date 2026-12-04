<template>
  <Teleport to="body">
    <Transition name="drawer-slide">
      <div v-if="uiStore.advisorOpen" class="drawer-overlay" @mousedown.self="uiStore.advisorOpen = false">
        <aside class="advisor-sheet" role="dialog" aria-label="Yukti AI Advisor">
          <header class="sheet-head">
            <div class="sheet-brand">
              <div class="sparkle-badge">
                <Sparkles :size="15" />
              </div>
              <div>
                <strong>Yukti AI Advisor</strong>
                <span>Live sales, stock &amp; pricing intelligence</span>
              </div>
            </div>
            <button class="sheet-close" aria-label="Close advisor" @click="uiStore.advisorOpen = false">
              <X :size="17" />
            </button>
          </header>

          <div v-if="!latestJobId" class="sheet-no-job">
            <Sparkles :size="24" style="color: var(--brand); margin-bottom: 8px" />
            <strong>Run a forecast first</strong>
            <p>Once you generate your first price forecast from Overview, Yukti AI Advisor can answer questions and propose actions from any screen.</p>
          </div>

          <template v-else>
            <div ref="msgBox" class="sheet-messages">
              <div v-if="messages.length === 0" class="sheet-welcome">
                <p class="welcome-kicker">Suggested prompts</p>
                <button
                  v-for="s in prompts"
                  :key="s"
                  class="prompt-card"
                  @click="askPrompt(s)"
                >
                  <span>{{ s }}</span>
                  <ArrowUpRight :size="14" />
                </button>
              </div>

              <div v-for="(msg, i) in messages" :key="i" class="msg-row" :class="msg.role">
                <div class="msg-bubble">
                  <div class="msg-text">{{ msg.content }}</div>

                  <div v-if="msg.proposals && msg.proposals.length" class="msg-proposals">
                    <div v-for="prop in msg.proposals" :key="prop.proposal_id" class="prop-pill">
                      <span>{{ prop.summary }}</span>
                      <n-button
                        v-if="!prop.confirmed && authStore.canManage"
                        size="tiny"
                        type="primary"
                        :loading="prop.confirming"
                        @click="approve(prop)"
                      >
                        Approve
                      </n-button>
                      <span v-else-if="prop.confirmed" class="approved-tag">Approved ✓</span>
                    </div>
                  </div>
                </div>
              </div>

              <div v-if="loading" class="msg-row assistant">
                <div class="msg-bubble typing"><span></span><span></span><span></span></div>
              </div>
            </div>

            <form class="sheet-input-bar" @submit.prevent="send">
              <input
                v-model="draft"
                class="sheet-input"
                placeholder="Ask Yukti anything about your data…"
                :disabled="loading"
              />
              <button type="submit" class="sheet-send-btn" :disabled="loading || !draft.trim()">
                <Send :size="15" />
              </button>
            </form>
          </template>
        </aside>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, nextTick, ref, watch } from 'vue'
import { toast } from 'vue-sonner'
import { ArrowUpRight, Send, Sparkles, X } from 'lucide-vue-next'
import { NButton } from 'naive-ui'
import { useAuthStore } from '@/stores/auth'
import { useTrainingStore } from '@/stores/training'
import { useUiStore } from '@/stores/ui'
import api from '@/services/api'

const authStore = useAuthStore()
const trainingStore = useTrainingStore()
const uiStore = useUiStore()

const draft = ref('')
const loading = ref(false)
const messages = ref([])
const msgBox = ref(null)

const latestJobId = computed(() => {
  const completed = trainingStore.jobs?.find((j) => j.status === 'completed')
  return completed?.unique_id || null
})

const prompts = computed(() =>
  authStore.isEmployee
    ? [
        'Which items are running low on stock?',
        'What were our top selling products this month?',
        'Were there any unusual sales spikes recently?',
      ]
    : [
        'What is my total revenue and top performing products?',
        'Which items are at risk of stocking out?',
        'Why did revenue change compared to the prior period?',
        'How accurate have recent demand forecasts been?',
      ]
)

watch(
  () => uiStore.advisorOpen,
  (open) => {
    if (open && !trainingStore.jobs?.length && authStore.isAuthenticated) {
      trainingStore.fetchHistory().catch(() => {})
    }
  }
)

function askPrompt(text) {
  draft.value = text
  send()
}

async function send() {
  if (!draft.value.trim() || loading.value || !latestJobId.value) return
  const q = draft.value.trim()
  messages.value.push({ role: 'user', content: q })
  draft.value = ''
  loading.value = true
  try {
    const res = await api.post(`/predictions/chat/${latestJobId.value}`, {
      message: q,
      history: messages.value.slice(0, -1).map((m) => ({ role: m.role, content: m.content })),
    })
    messages.value.push({
      role: 'assistant',
      content: res.data.response,
      proposals: (res.data.proposals || []).map((p) => ({ ...p, confirmed: false, confirming: false })),
    })
  } catch {
    messages.value.push({ role: 'assistant', content: 'Could not reach the advisor right now. Try again.' })
  } finally {
    loading.value = false
    await nextTick()
    if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
  }
}

async function approve(prop) {
  prop.confirming = true
  try {
    const res = await api.post('/predictions/chat/confirm-action', {
      action_type: prop.action_type,
      params: prop.params,
    })
    prop.confirmed = true
    toast.success(res.data?.message || 'Action approved and applied')
  } catch (err) {
    toast.error(err.response?.data?.detail || 'Could not apply action')
  } finally {
    prop.confirming = false
  }
}
</script>

<style scoped>
.drawer-overlay {
  position: fixed;
  inset: 0;
  z-index: 1900;
  background: rgba(5, 7, 12, 0.52);
  backdrop-filter: blur(4px);
  display: flex;
  justify-content: flex-end;
}

.advisor-sheet {
  width: min(100%, 420px);
  height: 100%;
  background: var(--surface);
  border-left: 1px solid var(--hairline-strong);
  box-shadow: var(--shadow-lg);
  display: flex;
  flex-direction: column;
}

.sheet-head {
  padding: 16px 18px;
  border-bottom: 1px solid var(--hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.sheet-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.sparkle-badge {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  color: var(--brand);
  display: grid;
  place-items: center;
}

.sheet-brand strong {
  display: block;
  font-size: 14px;
}

.sheet-brand span {
  font-size: 11.5px;
  color: var(--ink-3);
}

.sheet-close {
  border: 0;
  background: transparent;
  color: var(--ink-3);
  padding: 6px;
  border-radius: 7px;
  cursor: pointer;
}

.sheet-close:hover {
  background: var(--bg-hover);
  color: var(--ink);
}

.sheet-no-job {
  flex: 1;
  padding: 40px 28px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: var(--ink-2);
}

.sheet-no-job p {
  margin-top: 6px;
  font-size: 13px;
  color: var(--ink-3);
}

.sheet-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sheet-welcome {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.welcome-kicker {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-3);
  margin-bottom: 2px;
}

.prompt-card {
  border: 1px solid var(--hairline);
  background: var(--bg-subtle);
  color: var(--ink-2);
  padding: 11px 13px;
  border-radius: 10px;
  font-size: 12.5px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s;
}

.prompt-card:hover {
  border-color: var(--brand-border);
  color: var(--ink);
}

.msg-row {
  display: flex;
}
.msg-row.user {
  justify-content: flex-end;
}

.msg-bubble {
  max-width: 88%;
  padding: 10px 13px;
  border-radius: 12px;
  font-size: 13px;
  line-height: 1.5;
}

.msg-row.user .msg-bubble {
  background: var(--brand-solid);
  color: #ffffff;
  border-bottom-right-radius: 3px;
}

.msg-row.assistant .msg-bubble {
  background: var(--bg-subtle);
  border: 1px solid var(--hairline);
  color: var(--ink);
  border-bottom-left-radius: 3px;
}

.msg-text {
  white-space: pre-wrap;
}

.msg-proposals {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.prop-pill {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  font-size: 12px;
  font-weight: 600;
}

.approved-tag {
  color: var(--pos);
  font-size: 11.5px;
}

.sheet-input-bar {
  padding: 12px 14px;
  border-top: 1px solid var(--hairline);
  display: flex;
  gap: 8px;
}

.sheet-input {
  flex: 1;
  height: 38px;
  border-radius: 9px;
  border: 1px solid var(--hairline-strong);
  background: var(--bg-subtle);
  color: var(--ink);
  padding: 0 12px;
  font-size: 13px;
  outline: none;
}

.sheet-input:focus {
  border-color: var(--brand);
}

.sheet-send-btn {
  width: 38px;
  height: 38px;
  border-radius: 9px;
  border: 0;
  background: var(--brand-solid);
  color: #ffffff;
  display: grid;
  place-items: center;
  cursor: pointer;
}

.sheet-send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.typing span {
  display: inline-block;
  width: 5px;
  height: 5px;
  background: var(--ink-3);
  border-radius: 50%;
  margin: 0 2px;
  animation: bounce 1.2s infinite;
}
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce { 0%, 80%, 100% { transform: translateY(0); } 40% { transform: translateY(-5px); } }

.drawer-slide-enter-active,
.drawer-slide-leave-active {
  transition: opacity 0.2s ease;
}
.drawer-slide-enter-active .advisor-sheet,
.drawer-slide-leave-active .advisor-sheet {
  transition: transform 0.22s cubic-bezier(0.16, 1, 0.3, 1);
}
.drawer-slide-enter-from,
.drawer-slide-leave-to {
  opacity: 0;
}
.drawer-slide-enter-from .advisor-sheet,
.drawer-slide-leave-to .advisor-sheet {
  transform: translateX(100%);
}
</style>
