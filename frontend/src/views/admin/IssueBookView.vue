<template>
  <div class="page-container">
    <div class="page-header">
      <div>
        <h2 class="page-title">Issue Book</h2>
        <p class="page-subtitle">Guide a member through checkout in three quick steps</p>
      </div>
    </div>

    <!-- Success screen -->
    <div v-if="issuedRecord" class="card success-card">
      <div class="success-icon">
        <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
          <path d="M22 4L12 14.01l-3-3" />
        </svg>
      </div>
      <h3 class="success-title">Book issued successfully!</h3>
      <p class="success-sub">
        <strong>{{ issuedBook?.title }}</strong> is now on loan to
        <strong>{{ issuedMember?.name }}</strong>.
      </p>
      <div class="success-receipt">
        <div class="receipt-row"><span>Member</span><span class="receipt-val">{{ issuedMember?.name }} · {{ issuedMember?.memberCode }}</span></div>
        <div class="receipt-row"><span>Book</span><span class="receipt-val">{{ issuedBook?.title }} ({{ issuedBook?.uniqueCode }})</span></div>
        <div class="receipt-row"><span>Issued</span><span class="receipt-val">{{ formatDate(issuedRecord.issueDate) }}</span></div>
        <div class="receipt-row"><span>Due date</span><span class="receipt-val receipt-due">{{ formatDate(issuedRecord.dueDate) }}</span></div>
      </div>
      <div class="success-actions">
        <button class="btn btn-outline" @click="resetAll">Issue another book</button>
        <router-link to="/admin/reminders" class="btn btn-primary">View reminders</router-link>
      </div>
    </div>

    <!-- Wizard -->
    <div v-else class="card wizard-card">
      <!-- Stepper -->
      <div class="stepper">
        <div class="stepper-step" :class="{ active: step === 1, done: step > 1 }">
          <div class="stepper-dot">
            <svg v-if="step > 1" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5" /></svg>
            <span v-else>1</span>
          </div>
          <div class="stepper-label">Member</div>
        </div>
        <div class="stepper-line" :class="{ active: step > 1 }"></div>
        <div class="stepper-step" :class="{ active: step === 2, done: step > 2 }">
          <div class="stepper-dot">
            <svg v-if="step > 2" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5" /></svg>
            <span v-else>2</span>
          </div>
          <div class="stepper-label">Book</div>
        </div>
        <div class="stepper-line" :class="{ active: step > 2 }"></div>
        <div class="stepper-step" :class="{ active: step === 3 }">
          <div class="stepper-dot"><span>3</span></div>
          <div class="stepper-label">Confirm</div>
        </div>
      </div>

      <!-- Error banner -->
      <div v-if="message" class="alert" :class="success ? 'alert-success' : 'alert-danger'">{{ message }}</div>

      <!-- STEP 1: Member -->
      <div v-if="step === 1" class="step-panel">
        <div class="step-head">
          <h3 class="step-title">Who is borrowing?</h3>
          <span class="step-count">{{ filteredMembers.length }} member{{ filteredMembers.length !== 1 ? 's' : '' }}</span>
        </div>

        <div class="search-box">
          <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8" /><path d="M21 21l-4.35-4.35" /></svg>
          <input v-model="memberSearch" type="text" class="search-input" placeholder="Search by name, member code or email…" />
          <button v-if="memberSearch" class="search-clear" @click="memberSearch = ''">✕</button>
        </div>

        <div class="picker-list">
          <div v-if="auth.allMembers.length === 0" class="picker-empty">Loading members…</div>
          <div v-else-if="filteredMembers.length === 0" class="picker-empty">No members match your search.</div>
          <button
            v-for="m in filteredMembers"
            :key="m.id"
            class="picker-item member-item"
            :class="{ selected: form.memberId === m.id }"
            @click="selectMember(m)"
          >
            <span class="member-avatar" :style="{ background: avatarColor(m) }">{{ initials(m.name) }}</span>
            <span class="picker-item-main">
              <span class="picker-item-title">{{ m.name }}</span>
              <span class="picker-item-meta">{{ m.memberCode }} · {{ m.email }}</span>
            </span>
            <span class="picker-item-badge" :class="activeCount(m.id) >= 3 ? 'badge-out' : ''">
              {{ activeCount(m.id) }}/3 active
            </span>
            <span v-if="form.memberId === m.id" class="picker-check">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5" /></svg>
            </span>
          </button>
        </div>
      </div>

      <!-- STEP 2: Book -->
      <div v-if="step === 2" class="step-panel">
        <div class="step-head">
          <h3 class="step-title">Which book?</h3>
          <span class="step-count">{{ filteredBooks.length }} available</span>
        </div>

        <div class="search-box">
          <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8" /><path d="M21 21l-4.35-4.35" /></svg>
          <input v-model="bookSearch" type="text" class="search-input" placeholder="Search by title, author, code, section…" />
          <button v-if="bookSearch" class="search-clear" @click="bookSearch = ''">✕</button>
        </div>

        <div class="picker-list">
          <div v-if="bookStore.books.length === 0" class="picker-empty">Loading books…</div>
          <div v-else-if="filteredBooks.length === 0" class="picker-empty">No books match your search.</div>
          <button
            v-for="b in filteredBooks"
            :key="b.id"
            class="picker-item book-item"
            :class="{ selected: form.bookId === b.id }"
            :disabled="b.availableCopies <= 0 || activeBookIds.includes(b.id)"
            @click="selectBook(b)"
          >
            <span class="book-cover" :style="{ background: b.coverColor || '#2563eb' }">{{ b.title[0] }}</span>
            <span class="picker-item-main">
              <span class="picker-item-title">{{ b.title }}</span>
              <span class="picker-item-meta">{{ b.author }} · {{ b.section }} · Shelf {{ b.shelfNo }}</span>
              <span class="picker-item-sub">{{ b.uniqueCode }}</span>
            </span>
            <span
              class="picker-item-badge"
              :class="activeBookIds.includes(b.id) ? 'badge-out' : b.availableCopies > 0 ? 'badge-avail' : 'badge-out'"
            >
              {{ activeBookIds.includes(b.id) ? 'Already borrowed' : b.availableCopies > 0 ? b.availableCopies + ' available' : 'Out of stock' }}
            </span>
            <span v-if="form.bookId === b.id" class="picker-check">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5" /></svg>
            </span>
          </button>
        </div>
      </div>

      <!-- STEP 3: Confirm -->
      <div v-if="step === 3" class="step-panel">
        <h3 class="step-title">Review &amp; confirm</h3>

        <div class="confirm-grid">
          <div class="confirm-card" @click="step = 1">
            <span class="confirm-card-label">Member</span>
            <span class="member-avatar lg" :style="{ background: avatarColor(selectedMember) }">{{ initials(selectedMember?.name) }}</span>
            <span class="confirm-card-name">{{ selectedMember?.name }}</span>
            <span class="confirm-card-meta">{{ selectedMember?.memberCode }}</span>
            <span class="confirm-card-edit">Change</span>
          </div>

          <div class="confirm-arrow">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14" /><path d="M12 5l7 7-7 7" /></svg>
          </div>

          <div class="confirm-card" @click="step = 2">
            <span class="confirm-card-label">Book</span>
            <span class="book-cover lg" :style="{ background: selectedBook?.coverColor || '#2563eb' }">{{ selectedBook?.title?.[0] }}</span>
            <span class="confirm-card-name">{{ selectedBook?.title }}</span>
            <span class="confirm-card-meta">{{ selectedBook?.author }}</span>
            <span class="confirm-card-edit">Change</span>
          </div>
        </div>

        <div class="due-section">
          <span class="due-label">Loan period &amp; due date</span>
          <div class="due-chips">
            <button
              v-for="p in duePresets"
              :key="p.days"
              class="due-chip"
              :class="{ selected: duePreset === p.days }"
              @click="setPreset(p.days)"
            >
              <strong>{{ p.days }}</strong>
              <span>days</span>
            </button>
            <button class="due-chip custom" :class="{ selected: duePreset === 'custom' }" @click="duePreset = 'custom'">
              <span>Custom</span>
            </button>
          </div>

          <div v-if="duePreset === 'custom'" class="due-custom">
            <input type="date" v-model="customDate" class="form-input" :min="tomorrowStr" />
            <span v-if="!customDate" class="due-warn">Pick a due date to continue.</span>
          </div>

          <div class="due-summary">
            <span>📅 Due date</span>
            <strong>{{ effectiveDueDate ? formatDate(effectiveDueDate) : '—' }}</strong>
            <span class="due-note">{{ effectiveDueDate ? dayDiff(effectiveDueDate) + ' day loan' : '' }}</span>
          </div>
        </div>
      </div>

      <!-- Wizard footer -->
      <div class="wizard-footer">
        <button v-if="step > 1" class="btn btn-ghost" @click="step--">← Back</button>
        <div class="footer-spacer"></div>
        <button v-if="step < 3" class="btn btn-primary" :disabled="!canContinue" @click="step++">
          Continue →
        </button>
        <button
          v-else
          class="btn btn-primary btn-lg"
          :disabled="!canIssue"
          @click="handleIssue"
        >
          <span v-if="isSubmitting" class="btn-spinner"></span>
          {{ isSubmitting ? 'Issuing…' : 'Issue Book' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()

const step = ref(1)
const form = reactive({ memberId: null, bookId: null })
const memberSearch = ref('')
const bookSearch = ref('')
const message = ref('')
const success = ref(false)
const isSubmitting = ref(false)
const issuedRecord = ref(null)

const duePresets = [
  { days: 7 },
  { days: 14 },
  { days: 21 },
  { days: 30 },
]
const duePreset = ref(14)
const customDate = ref('')

onMounted(async () => {
  if (auth.allMembers.length === 0) await auth.fetchUsers()
  if (bookStore.books.length === 0) await bookStore.fetchBooks()
  await borrowStore.fetchAllBorrows()
})

const tomorrowStr = computed(() => {
  const d = new Date(); d.setDate(d.getDate() + 1)
  return d.toISOString().split('T')[0]
})

const filteredMembers = computed(() => {
  const q = memberSearch.value.toLowerCase().trim()
  if (!q) return auth.allMembers
  return auth.allMembers.filter(m =>
    m.name.toLowerCase().includes(q) ||
    m.memberCode.toLowerCase().includes(q) ||
    (m.email || '').toLowerCase().includes(q)
  )
})

const filteredBooks = computed(() => {
  const q = bookSearch.value.toLowerCase().trim()
  const base = bookStore.books
  const list = q ? base.filter(b =>
    b.title.toLowerCase().includes(q) ||
    b.author.toLowerCase().includes(q) ||
    b.section.toLowerCase().includes(q) ||
    b.uniqueCode.toLowerCase().includes(q)
  ) : base
  return [...list].sort((a, b) => (b.availableCopies > 0) - (a.availableCopies > 0))
})

const selectedMember = computed(() => auth.getMember(form.memberId))
const selectedBook = computed(() => bookStore.getBook(form.bookId))
const issuedMember = computed(() => auth.getMember(issuedRecord.value?.memberId))
const issuedBook = computed(() => bookStore.getBook(issuedRecord.value?.bookId))

const activeBookIds = computed(() =>
  borrowStore.getActiveRecords(form.memberId).map(r => r.bookId)
)

const effectiveDueDate = computed(() => {
  if (duePreset.value === 'custom') return customDate.value || ''
  const d = new Date()
  d.setDate(d.getDate() + duePreset.value)
  return d.toISOString().split('T')[0]
})

const canContinue = computed(() =>
  step.value === 1 ? !!form.memberId : !!form.bookId
)
const canIssue = computed(() =>
  form.memberId && form.bookId && (duePreset.value !== 'custom' || !!customDate.value) && !isSubmitting.value
)

function initials(name) {
  return (name || '?').split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
}

function avatarColor(member) {
  const palette = ['#2563eb', '#7c3aed', '#0891b2', '#16a34a', '#d97706', '#dc2626']
  let hash = 0
  const seed = member?.memberCode || member?.name || '?'
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0
  return palette[hash % palette.length]
}

function activeCount(memberId) {
  return borrowStore.getActiveRecords(memberId).length
}

function selectMember(m) {
  form.memberId = m.id
  if (form.bookId && activeBookIds.value.includes(form.bookId)) {
    form.bookId = null
    message.value = `${m.name} already has this book on loan. Please pick a different book.`
    success.value = false
  }
}
function selectBook(b) {
  if (b.availableCopies <= 0 || activeBookIds.value.includes(b.id)) return
  form.bookId = b.id
}

function setPreset(days) {
  duePreset.value = days
}

function formatDate(dateStr) {
  if (!dateStr) return '—'
  return new Date(dateStr).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}

function dayDiff(dateStr) {
  const d = new Date(dateStr)
  const today = new Date()
  return Math.max(1, Math.round((d - today) / (1000 * 60 * 60 * 24)))
}

async function handleIssue() {
  if (!canIssue.value) return
  if (activeBookIds.value.includes(form.bookId)) {
    success.value = false
    message.value = `${selectedMember.value?.name} already has this book on loan. Please pick a different book.`
    form.bookId = null
    step.value = 2
    return
  }
  isSubmitting.value = true
  message.value = ''
  try {
    const result = await borrowStore.issueBook(form.memberId, form.bookId, effectiveDueDate.value || null)
    if (result.success) {
      issuedRecord.value = result.record
    } else {
      success.value = false
      message.value = result.message || 'Failed to issue book'
      step.value = 3
    }
  } catch (e) {
    success.value = false
    message.value = 'An error occurred while issuing the book.'
  } finally {
    isSubmitting.value = false
  }
}

function resetAll() {
  issuedRecord.value = null
  form.memberId = null
  form.bookId = null
  memberSearch.value = ''
  bookSearch.value = ''
  message.value = ''
  success.value = false
  duePreset.value = 14
  customDate.value = ''
  step.value = 1
}
</script>

<style scoped>
.page-subtitle { font-size: 0.9rem; color: var(--text-light); margin-top: 4px; }

.wizard-card {
  max-width: 820px; margin: 0 auto;
  padding: 28px 32px 20px;
}

/* ── Stepper ─────────────────────────────── */
.stepper { display: flex; align-items: flex-start; margin-bottom: 28px; }
.stepper-step { display: flex; flex-direction: column; align-items: center; gap: 8px; width: 90px; flex-shrink: 0; }
.stepper-dot {
  width: 38px; height: 38px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  background: var(--bg); color: var(--text-light);
  border: 2px solid var(--border); font-weight: 700; font-size: 0.9rem;
  transition: all var(--transition);
}
.stepper-step.active .stepper-dot {
  background: var(--primary); border-color: var(--primary); color: #fff;
  box-shadow: 0 0 0 5px var(--primary-light);
}
.stepper-step.done .stepper-dot {
  background: var(--success); border-color: var(--success); color: #fff;
}
.stepper-label { font-size: 0.8rem; font-weight: 600; color: var(--text-light); transition: color var(--transition); }
.stepper-step.active .stepper-label { color: var(--primary); }
.stepper-step.done .stepper-label { color: var(--success); }
.stepper-line {
  flex: 1; height: 2px; margin-top: 18px;
  background: var(--border); border-radius: 1px; transition: background var(--transition);
}
.stepper-line.active { background: var(--success); }

/* ── Step panels ─────────────────────────── */
.step-panel { min-height: 300px; }
.step-head { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 16px; }
.step-title { font-size: 1.1rem; font-weight: 700; }
.step-count { font-size: 0.78rem; color: var(--text-light); font-weight: 600; }

.search-box { position: relative; margin-bottom: 14px; }
.search-icon { position: absolute; left: 14px; top: 50%; transform: translateY(-50%); color: var(--text-light); }
.search-input {
  width: 100%; padding: 11px 42px 11px 42px;
  border: 1px solid var(--border); border-radius: var(--radius-md);
  font-size: 0.9rem; background: var(--bg-card); color: var(--text);
  transition: border-color var(--transition), box-shadow var(--transition);
}
.search-input:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px var(--primary-light); }
.search-clear {
  position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
  background: var(--bg); color: var(--text-light); width: 24px; height: 24px;
  border-radius: 50%; font-size: 0.7rem;
}
.search-clear:hover { color: var(--text); }

.picker-list {
  display: flex; flex-direction: column; gap: 8px;
  max-height: 360px; overflow-y: auto; padding-right: 4px;
}
.picker-empty { text-align: center; color: var(--text-light); padding: 32px 0; font-size: 0.9rem; }

.picker-item {
  display: flex; align-items: center; gap: 12px; width: 100%;
  padding: 11px 14px; text-align: left;
  border: 1px solid var(--border); border-radius: var(--radius-md);
  background: var(--bg-card); color: var(--text);
  transition: all var(--transition);
}
.picker-item:hover:not(:disabled) { border-color: var(--primary); background: var(--primary-light); transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.picker-item.selected {
  border-color: var(--primary); background: var(--primary-light);
  box-shadow: 0 0 0 2px var(--primary-light);
}
.picker-item:disabled { opacity: 0.55; cursor: not-allowed; }

.member-avatar {
  width: 40px; height: 40px; border-radius: 50%; flex-shrink: 0;
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.8rem;
}
.member-avatar.lg { width: 52px; height: 52px; font-size: 1rem; }

.book-cover {
  width: 40px; height: 54px; border-radius: 5px; flex-shrink: 0;
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.9rem;
  box-shadow: var(--shadow-sm);
}
.book-cover.lg { width: 50px; height: 68px; font-size: 1.1rem; }

.picker-item-main { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 1px; }
.picker-item-title { font-weight: 600; font-size: 0.9rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.picker-item-meta { font-size: 0.75rem; color: var(--text-secondary); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.picker-item-sub { font-size: 0.7rem; color: var(--text-light); }

.picker-item-badge {
  flex-shrink: 0; font-size: 0.7rem; font-weight: 700;
  padding: 3px 9px; border-radius: 20px; white-space: nowrap;
}
.badge-avail { background: var(--success-light); color: var(--success); }
.badge-out { background: var(--danger-light); color: var(--danger); }

.picker-check {
  width: 26px; height: 26px; border-radius: 50%; flex-shrink: 0;
  background: var(--primary); color: #fff;
  display: flex; align-items: center; justify-content: center;
}

/* ── Confirm step ────────────────────────── */
.confirm-grid { display: flex; align-items: center; gap: 14px; margin: 20px 0 24px; }
.confirm-card {
  flex: 1; position: relative;
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  padding: 22px 16px; text-align: center; cursor: pointer;
  border: 1px solid var(--border); border-radius: var(--radius-lg);
  background: var(--bg-card); transition: all var(--transition);
}
.confirm-card:hover { border-color: var(--primary); box-shadow: var(--shadow-md); transform: translateY(-2px); }
.confirm-card-label { font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-light); }
.confirm-card-name { font-weight: 700; font-size: 0.95rem; text-align: center; line-height: 1.3; }
.confirm-card-meta { font-size: 0.78rem; color: var(--text-secondary); }
.confirm-card-edit { margin-top: 6px; font-size: 0.75rem; font-weight: 600; color: var(--primary); }
.confirm-arrow { color: var(--text-light); flex-shrink: 0; }

.due-section {
  border: 1px solid var(--border); border-radius: var(--radius-lg);
  padding: 18px 20px; background: var(--bg-card);
}
.due-label { display: block; font-weight: 700; font-size: 0.85rem; margin-bottom: 12px; }
.due-chips { display: flex; gap: 8px; flex-wrap: wrap; }
.due-chip {
  display: flex; align-items: baseline; gap: 3px;
  padding: 7px 14px; border: 1px solid var(--border);
  border-radius: 20px; background: var(--bg-card); color: var(--text-secondary);
  font-size: 0.8rem; transition: all var(--transition);
}
.due-chip strong { font-size: 0.9rem; }
.due-chip:hover { border-color: var(--primary); color: var(--primary); }
.due-chip.selected { background: var(--primary); border-color: var(--primary); color: #fff; box-shadow: 0 3px 10px rgba(37,99,235,0.3); }
.due-chip.custom span { font-size: 0.85rem; font-weight: 600; }

.due-custom { margin-top: 12px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.due-custom .form-input { width: 200px; }
.due-warn { font-size: 0.78rem; color: var(--warning); font-weight: 600; }

.due-summary {
  display: flex; align-items: center; gap: 10px;
  margin-top: 14px; padding-top: 14px; border-top: 1px dashed var(--border);
  font-size: 0.88rem;
}
.due-summary strong { color: var(--primary); font-size: 1rem; }
.due-note { margin-left: auto; font-size: 0.75rem; color: var(--text-light); }

/* ── Wizard footer ───────────────────────── */
.wizard-footer { display: flex; align-items: center; gap: 10px; margin-top: 24px; padding-top: 18px; border-top: 1px solid var(--border-light); }
.footer-spacer { flex: 1; }
.btn-spinner {
  width: 15px; height: 15px; border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.35); border-top-color: #fff;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ── Alert ───────────────────────────────── */
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; margin-bottom: 16px; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }

/* ── Success screen ──────────────────────── */
.success-card {
  max-width: 560px; margin: 0 auto;
  padding: 40px 36px; text-align: center;
}
.success-icon {
  width: 84px; height: 84px; margin: 0 auto 18px;
  border-radius: 50%; background: var(--success-light); color: var(--success);
  display: flex; align-items: center; justify-content: center;
  animation: popIn 0.4s ease both;
}
@keyframes popIn {
  from { transform: scale(0.5); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}
.success-title { font-size: 1.3rem; font-weight: 700; }
.success-sub { font-size: 0.92rem; color: var(--text-secondary); margin-top: 6px; margin-bottom: 22px; }
.success-receipt {
  text-align: left; border: 1px solid var(--border); border-radius: var(--radius-lg);
  padding: 16px 18px; margin-bottom: 24px; background: var(--bg);
}
.receipt-row { display: flex; justify-content: space-between; gap: 12px; padding: 7px 0; font-size: 0.85rem; border-bottom: 1px dashed var(--border); }
.receipt-row:last-child { border-bottom: none; }
.receipt-row span:first-child { color: var(--text-light); }
.receipt-val { font-weight: 600; text-align: right; }
.receipt-due { color: var(--primary); }
.success-actions { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }

/* Responsive */
@media (max-width: 768px) {
  .wizard-card { padding: 20px 16px 16px; }
  .stepper-step { width: 70px; }
  .confirm-grid { flex-direction: column; }
  .confirm-arrow { transform: rotate(90deg); }
  .picker-item-badge { display: none; }
}
</style>
