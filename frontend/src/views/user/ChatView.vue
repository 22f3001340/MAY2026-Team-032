<template>
  <div class="chat-page">
    <header class="chat-header">
      <div class="chat-header-info">
        <div class="bot-avatar">
          <span class="bot-avatar-ring"></span>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="4" y="8" width="16" height="12" rx="3" />
            <path d="M12 8V4" />
            <path d="M8 4h8" />
            <path d="M9 13h6" />
            <path d="M9 16h4" />
          </svg>
        </div>
        <div class="chat-header-text">
          <h2 class="chat-title">Library Assistant</h2>
          <div class="chat-subtitle">
            <span class="status-dot" :class="{ 'status-typing': isTyping }"></span>
            {{ isTyping ? 'Thinking…' : 'Online · Powered by Gemini AI' }}
          </div>
        </div>
      </div>

      <div class="chat-header-actions">
        <button
          v-if="messages.length"
          class="icon-btn clear-btn"
          :title="confirmClear ? 'Click again to confirm' : 'Clear conversation'"
          @click="toggleClear"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M3 6h18" />
            <path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2" />
            <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
          </svg>
          <span>{{ confirmClear ? 'Confirm?' : 'Clear' }}</span>
        </button>
      </div>
    </header>

    <div class="chat-body" ref="chatBody">
      <div class="chat-inner">
        <!-- Welcome screen -->
        <div v-if="messages.length === 0" class="welcome-screen">
          <div class="welcome-icon">
            <span class="welcome-glow"></span>
            <span>📚</span>
          </div>
          <h3 class="welcome-title">Hi{{ auth.currentUser?.name ? ', ' + auth.currentUser.name.split(' ')[0] : '' }}! I'm your Library Assistant</h3>
          <p class="welcome-sub">Ask me about books, availability, and recommendations — I'll search the live library catalog for you.</p>

          <div class="capability-heading">
            <span class="capability-heading-bar"></span>
            <strong>What can I ask?</strong>
            <span class="capability-heading-bar"></span>
          </div>

          <div class="capability-grid">
            <div v-for="cap in capabilities" :key="cap.title" class="capability-card">
              <div class="capability-head">
                <span class="capability-icon">{{ cap.icon }}</span>
                <div class="capability-label">
                  <strong>{{ cap.title }}</strong>
                  <small>{{ cap.desc }}</small>
                </div>
              </div>
              <div class="capability-examples">
                <button
                  v-for="q in cap.examples"
                  :key="q"
                  class="example-chip"
                  :disabled="isTyping"
                  @click="sendSuggestion(q)"
                >
                  {{ q }}
                </button>
              </div>
            </div>
          </div>

          <p class="or-type">or just type your own question below</p>
        </div>

        <!-- Messages -->
        <template v-for="(msg, i) in messages" :key="i">
          <div class="message-row" :class="msg.role">
            <div v-if="msg.role === 'assistant'" class="msg-avatar bot-msg-avatar">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="4" y="8" width="16" height="12" rx="3" />
                <path d="M12 8V4" />
                <path d="M8 4h8" />
              </svg>
            </div>
            <div class="message-bubble" :class="msg.role">
              <span v-if="msg.role === 'assistant'" class="bubble-label">Library Assistant</span>
              <div class="message-text" v-html="renderMarkdown(msg.content)"></div>
              <div class="message-meta">
                <span class="message-time">{{ formatTime(msg.time) }}</span>
                <button
                  v-if="msg.role === 'assistant'"
                  class="copy-btn"
                  title="Copy reply"
                  @click="copyText(msg.content)"
                >
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="9" y="9" width="13" height="13" rx="2" />
                    <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
                  </svg>
                </button>
              </div>
            </div>
            <div v-if="msg.role === 'user'" class="msg-avatar user-msg-avatar">{{ userInitials }}</div>
          </div>
        </template>

        <!-- Typing indicator -->
        <div v-if="isTyping" class="message-row assistant">
          <div class="msg-avatar bot-msg-avatar">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="4" y="8" width="16" height="12" rx="3" />
              <path d="M12 8V4" />
              <path d="M8 4h8" />
            </svg>
          </div>
          <div class="message-bubble assistant typing-bubble">
            <span class="dot"></span><span class="dot"></span><span class="dot"></span>
          </div>
        </div>
      </div>
    </div>

    <div class="chat-input-area">
      <div class="chat-input-row">
        <textarea
          ref="inputRef"
          v-model="inputText"
          class="chat-input"
          placeholder="Ask about books, availability, recommendations…"
          rows="1"
          @keydown.enter.prevent="handleEnter"
          @input="autoResize"
        ></textarea>
        <button
          class="send-btn"
          :class="{ 'is-typing': isTyping }"
          :disabled="!inputText.trim() || isTyping"
          @click="sendMessage"
          :title="isTyping ? 'Assistant is responding…' : 'Send message'"
        >
          <svg v-if="!isTyping" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M22 2L11 13" />
            <path d="M22 2l-7 20-4-9-9-4 20-7z" />
          </svg>
          <span v-else class="send-spinner"></span>
        </button>
      </div>
      <p class="chat-hint">Press <kbd>Enter</kbd> to send · <kbd>Shift</kbd> + <kbd>Enter</kbd> for a new line</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { apiFetch } from '../../composables/api'

const auth = useAuthStore()
const messages = ref([])
const inputText = ref('')
const isTyping = ref(false)
const confirmClear = ref(false)
const chatBody = ref(null)
const inputRef = ref(null)

const userInitials = computed(() =>
  auth.currentUser?.name?.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || 'U'
)

const capabilities = [
  {
    icon: '🔍',
    title: 'Find a book',
    desc: 'Search the catalog by title, author, or section',
    examples: [
      'Do you have "The Alchemist"?',
      'Find books by the author of Atomic Habits',
      'What books are in the Science section?',
    ],
  },
  {
    icon: '📦',
    title: 'Check availability',
    desc: 'Live stock status of any title',
    examples: [
      'Is Clean Code available right now?',
      'How many copies of The Alchemist are in stock?',
    ],
  },
  {
    icon: '✨',
    title: 'Get recommendations',
    desc: 'Curated picks from our real catalog',
    examples: [
      'Recommend me a book on programming',
      'Suggest a popular fiction book',
    ],
  },
  {
    icon: '💬',
    title: 'Ask anything',
    desc: 'General help about the library',
    examples: [
      'How do I renew a borrowed book?',
      'How are late fines calculated?',
    ],
  },
]

onMounted(() => {
  inputRef.value?.focus()
})

function formatTime(date) {
  return new Date(date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

function inline(str) {
  return str
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')
}

function renderMarkdown(text) {
  if (!text) return ''
  const escaped = escapeHtml(text)
  const codeBlocks = []
  let src = escaped.replace(/```(?:\w+)?\n?([\s\S]*?)```/g, (_, code) => {
    codeBlocks.push(code.trim())
    return `\u0000CODE${codeBlocks.length - 1}\u0000`
  })

  const lines = src.split('\n')
  const html = []
  let listType = null

  const flushList = () => {
    if (listType) { html.push(`</${listType}>`); listType = null }
  }

  for (const line of lines) {
    let m
    if (m = line.match(/^### (.*)$/)) { flushList(); html.push(`<h4>${inline(m[1])}</h4>`) }
    else if (m = line.match(/^## (.*)$/)) { flushList(); html.push(`<h3>${inline(m[1])}</h3>`) }
    else if (m = line.match(/^# (.*)$/)) { flushList(); html.push(`<h2>${inline(m[1])}</h2>`) }
    else if (m = line.match(/^&gt; (.*)$/)) { flushList(); html.push(`<blockquote>${inline(m[1])}</blockquote>`) }
    else if (m = line.match(/^[-*] (.*)$/)) {
      if (listType !== 'ul') { flushList(); html.push('<ul>'); listType = 'ul' }
      html.push(`<li>${inline(m[1])}</li>`)
    }
    else if (m = line.match(/^\d+\. (.*)$/)) {
      if (listType !== 'ol') { flushList(); html.push('<ol>'); listType = 'ol' }
      html.push(`<li>${inline(m[1])}</li>`)
    }
    else if (line.trim() === '') { flushList() }
    else if (line.startsWith('\u0000CODE')) { flushList(); html.push(line) }
    else { flushList(); html.push(`<p>${inline(line)}</p>`) }
  }
  flushList()

  return html.join('').replace(/\u0000CODE(\d+)\u0000/g, (_, i) =>
    `<pre class="code-block"><code>${codeBlocks[Number(i)]}</code></pre>`
  )
}

function autoResize() {
  const el = inputRef.value
  if (el) { el.style.height = 'auto'; el.style.height = Math.min(el.scrollHeight, 120) + 'px' }
}

function handleEnter(e) {
  if (e.shiftKey) return
  sendMessage()
}

async function sendSuggestion(text) {
  inputText.value = text
  await sendMessage()
}

async function scrollToBottom() {
  await nextTick()
  if (chatBody.value) chatBody.value.scrollTop = chatBody.value.scrollHeight
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text)
  } catch (e) {
    const ta = document.createElement('textarea')
    ta.value = text
    document.body.appendChild(ta)
    ta.select()
    document.execCommand('copy')
    ta.remove()
  }
}

function toggleClear() {
  if (confirmClear.value) {
    messages.value = []
    confirmClear.value = false
    inputRef.value?.focus()
  } else {
    confirmClear.value = true
    setTimeout(() => { confirmClear.value = false }, 2500)
  }
}

async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || isTyping.value) return

  messages.value.push({ role: 'user', content: text, time: new Date() })
  inputText.value = ''
  if (inputRef.value) inputRef.value.style.height = 'auto'
  isTyping.value = true
  await scrollToBottom()

  try {
    const response = await apiFetch('/chat', {
      method: 'POST',
      body: JSON.stringify({ message: text })
    })
    if (response.ok) {
      const data = await response.json()
      messages.value.push({ role: 'assistant', content: data.response || 'Sorry, I could not generate a response.', time: new Date() })
    } else {
      messages.value.push({ role: 'assistant', content: '⚠️ The AI service returned an error. Please try again.', time: new Date() })
    }
  } catch (e) {
    messages.value.push({ role: 'assistant', content: '❌ Network error. Please check your connection.', time: new Date() })
  } finally {
    isTyping.value = false
    await scrollToBottom()
  }
}
</script>

<style scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - var(--navbar-height));
  background: var(--bg);
}

/* ---------- Header ---------- */
.chat-header {
  padding: 14px 24px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-card);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  z-index: 5;
}
.chat-header-info { display: flex; align-items: center; gap: 14px; min-width: 0; }

.bot-avatar {
  position: relative;
  width: 46px; height: 46px; border-radius: 14px;
  background: linear-gradient(135deg, #2563eb, #7c3aed);
  color: #fff;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.35);
}
.bot-avatar-ring {
  position: absolute; inset: -3px; border-radius: 16px;
  border: 2px solid rgba(124, 58, 237, 0.35);
  animation: ringPulse 2.5s ease-in-out infinite;
}
@keyframes ringPulse {
  0%, 100% { transform: scale(1); opacity: 0.8; }
  50% { transform: scale(1.12); opacity: 0.25; }
}

.chat-header-text { min-width: 0; }
.chat-title { font-size: 1.05rem; font-weight: 700; margin: 0; color: var(--text); }
.chat-subtitle {
  display: flex; align-items: center; gap: 6px;
  font-size: 0.75rem; color: var(--text-light); margin: 0;
}
.status-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--success); box-shadow: 0 0 0 3px var(--success-light);
}
.status-dot.status-typing { background: var(--warning); box-shadow: 0 0 0 3px var(--warning-light); }

.chat-header-actions { display: flex; align-items: center; gap: 8px; }
.icon-btn {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 7px 12px; border-radius: var(--radius);
  border: 1px solid var(--border); background: var(--bg-card);
  color: var(--text-secondary); font-size: 0.8rem; font-weight: 600;
  transition: all var(--transition);
}
.icon-btn:hover { background: var(--danger-light); border-color: var(--danger); color: var(--danger); }

/* ---------- Body ---------- */
.chat-body {
  flex: 1; overflow-y: auto;
  background:
    radial-gradient(600px 240px at 15% 0%, rgba(37, 99, 235, 0.06), transparent 60%),
    radial-gradient(600px 240px at 85% 10%, rgba(124, 58, 237, 0.06), transparent 60%),
    var(--bg);
}
.chat-inner {
  max-width: 860px; margin: 0 auto;
  padding: 28px 24px 24px;
  display: flex; flex-direction: column; gap: 18px;
}

/* Welcome screen */
.welcome-screen {
  text-align: center; margin: auto; max-width: 560px;
  padding: 24px 8px;
}
.welcome-icon {
  position: relative; width: 84px; height: 84px; margin: 0 auto 20px;
  border-radius: 26px;
  background: linear-gradient(135deg, #2563eb, #7c3aed);
  display: flex; align-items: center; justify-content: center;
  font-size: 2.4rem;
  box-shadow: 0 12px 32px rgba(37, 99, 235, 0.3);
}
.welcome-glow {
  position: absolute; inset: -8px; border-radius: 32px;
  background: linear-gradient(135deg, rgba(37,99,235,0.35), rgba(124,58,237,0.35));
  filter: blur(18px); z-index: -1;
  animation: glowPulse 3s ease-in-out infinite;
}
@keyframes glowPulse {
  0%, 100% { opacity: 0.6; transform: scale(0.95); }
  50% { opacity: 1; transform: scale(1.05); }
}
.welcome-title { font-size: 1.35rem; font-weight: 700; color: var(--text); }
.welcome-sub { font-size: 0.92rem; color: var(--text-secondary); margin-top: 8px; margin-bottom: 28px; line-height: 1.6; }

.capability-heading {
  display: flex; align-items: center; gap: 10px;
  margin-bottom: 14px; color: var(--text-light);
  font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase;
}
.capability-heading-bar { flex: 1; height: 1px; background: var(--border); }

.capability-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.capability-card {
  padding: 14px;
  border: 1px solid var(--border); border-radius: var(--radius-md);
  background: var(--bg-card); text-align: left;
  box-shadow: var(--shadow-sm);
  transition: all var(--transition);
}
.capability-card:hover {
  transform: translateY(-2px);
  border-color: var(--primary);
  box-shadow: var(--shadow-md);
}
.capability-head { display: flex; align-items: center; gap: 12px; }
.capability-icon {
  width: 40px; height: 40px; border-radius: 10px; flex-shrink: 0;
  background: var(--bg); display: flex; align-items: center; justify-content: center;
  font-size: 1.25rem;
}
.capability-label { display: flex; flex-direction: column; gap: 1px; min-width: 0; }
.capability-label strong { font-size: 0.86rem; }
.capability-label small { font-size: 0.72rem; color: var(--text-light); }

.capability-examples { display: flex; flex-direction: column; gap: 6px; margin-top: 12px; }
.example-chip {
  padding: 8px 12px; text-align: left;
  border: 1px dashed var(--border); border-radius: var(--radius);
  background: var(--bg); color: var(--text-secondary);
  font-size: 0.78rem; line-height: 1.4;
  transition: all var(--transition);
}
.example-chip:hover:not(:disabled) {
  border-color: var(--primary); border-style: solid;
  background: var(--primary-light); color: var(--primary);
}
.example-chip:disabled { opacity: 0.55; cursor: not-allowed; }

.or-type {
  margin-top: 18px; font-size: 0.78rem; color: var(--text-light);
}

/* Messages */
.message-row {
  display: flex; align-items: flex-end; gap: 10px;
  animation: msgIn 0.3s ease both;
}
@keyframes msgIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
.message-row.user { flex-direction: row-reverse; }

.msg-avatar {
  width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
}
.bot-msg-avatar {
  background: linear-gradient(135deg, #2563eb, #7c3aed); color: #fff;
  box-shadow: 0 2px 8px rgba(37, 99, 235, 0.3);
}
.user-msg-avatar {
  background: var(--primary); color: #fff;
  font-weight: 700; font-size: 0.72rem;
}

.message-bubble {
  max-width: 74%; padding: 10px 16px;
  border-radius: 18px; font-size: 0.9rem; line-height: 1.55;
  position: relative;
}
.message-bubble.assistant {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-bottom-left-radius: 6px;
  color: var(--text);
  box-shadow: var(--shadow-sm);
}
.message-bubble.user {
  background: linear-gradient(135deg, var(--primary), #4f46e5);
  color: #fff;
  border-bottom-right-radius: 6px;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.28);
}

.bubble-label {
  display: block; font-size: 0.68rem; font-weight: 700;
  text-transform: uppercase; letter-spacing: 0.04em;
  color: var(--text-light); margin-bottom: 4px;
}

.message-text :deep(p) { margin: 0 0 8px; }
.message-text :deep(p:last-child) { margin-bottom: 0; }
.message-text :deep(strong) { font-weight: 700; }
.message-text :deep(h2), .message-text :deep(h3), .message-text :deep(h4) {
  margin: 10px 0 6px; font-weight: 700;
}
.message-text :deep(h2) { font-size: 1.15rem; }
.message-text :deep(h3) { font-size: 1.05rem; }
.message-text :deep(h4) { font-size: 0.95rem; }
.message-text :deep(ul), .message-text :deep(ol) { margin: 6px 0; padding-left: 20px; }
.message-text :deep(li) { margin: 3px 0; }
.message-text :deep(code) {
  background: var(--bg); padding: 2px 6px; border-radius: 4px;
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: 0.84em;
}
.message-bubble.user :deep(code) { background: rgba(255,255,255,0.2); color: #fff; }
.message-text :deep(pre.code-block) {
  background: #0f172a; color: #e2e8f0; padding: 12px 14px;
  border-radius: var(--radius-md); overflow-x: auto;
  margin: 8px 0; font-size: 0.82rem; line-height: 1.5;
}
.message-text :deep(pre.code-block code) { background: transparent; color: inherit; padding: 0; }
.message-text :deep(blockquote) {
  border-left: 3px solid var(--primary); padding: 4px 12px;
  margin: 8px 0; color: var(--text-secondary); background: var(--bg);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
}
.message-text :deep(a) { color: var(--primary); text-decoration: underline; }
.message-bubble.user :deep(a) { color: #fff; }

.message-meta {
  display: flex; align-items: center; justify-content: flex-end; gap: 8px;
  margin-top: 4px;
}
.message-time { font-size: 0.64rem; opacity: 0.6; }
.message-bubble.user .message-time { color: rgba(255,255,255,0.75); }
.copy-btn {
  display: inline-flex; align-items: center; justify-content: center;
  background: transparent; color: var(--text-light);
  padding: 3px; border-radius: 4px; opacity: 0;
  transition: all var(--transition);
}
.message-bubble.assistant:hover .copy-btn { opacity: 1; }
.copy-btn:hover { background: var(--bg); color: var(--text); }

/* Typing indicator */
.typing-bubble { padding: 14px 20px; display: flex; gap: 5px; align-items: center; }
.dot {
  width: 7px; height: 7px; border-radius: 50%; background: var(--text-light);
  animation: bounce 1.4s infinite ease-in-out both;
}
.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
  0%, 80%, 100% { transform: scale(0.4); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

/* ---------- Input ---------- */
.chat-input-area {
  padding: 12px 24px 14px;
  border-top: 1px solid var(--border);
  background: var(--bg-card);
}
.chat-input-row {
  max-width: 860px; margin: 0 auto;
  display: flex; gap: 10px; align-items: flex-end;
}
.chat-input {
  flex: 1; padding: 12px 16px; border: 1px solid var(--border);
  border-radius: 20px; resize: none; font-family: inherit;
  font-size: 0.9rem; outline: none; background: var(--bg);
  color: var(--text); max-height: 120px; line-height: 1.5;
  transition: border-color var(--transition), box-shadow var(--transition);
}
.chat-input:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-light);
}
.send-btn {
  width: 44px; height: 44px; border-radius: 50%;
  background: linear-gradient(135deg, var(--primary), #4f46e5);
  color: #fff;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; transition: all var(--transition);
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
}
.send-btn:hover:not(:disabled) { transform: scale(1.08); box-shadow: 0 6px 16px rgba(37, 99, 235, 0.4); }
.send-btn:active:not(:disabled) { transform: scale(0.96); }
.send-btn:disabled { opacity: 0.45; cursor: not-allowed; box-shadow: none; }
.send-btn.is-typing { background: var(--secondary); }
.send-spinner {
  width: 18px; height: 18px; border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.35); border-top-color: #fff;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.chat-hint {
  max-width: 860px; margin: 8px auto 0;
  font-size: 0.68rem; color: var(--text-light); text-align: center;
}
.chat-hint kbd {
  background: var(--bg); border: 1px solid var(--border);
  border-bottom-width: 2px; border-radius: 4px;
  padding: 1px 5px; font-size: 0.66rem; font-family: inherit;
}

/* Responsive */
@media (max-width: 768px) {
  .chat-header { padding: 12px 16px; }
  .chat-inner { padding: 20px 12px 16px; gap: 14px; }
  .chat-input-area { padding: 10px 12px 12px; }
  .capability-grid { grid-template-columns: 1fr; }
  .message-bubble { max-width: 82%; }
  .chat-header-actions .icon-btn span { display: none; }
  .chat-header-actions .icon-btn { padding: 8px; }
}
</style>