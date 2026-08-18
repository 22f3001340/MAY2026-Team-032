<template>
  <div class="page-container">
    <div class="page-header">
      <div>
        <h2 class="page-title">Return Book</h2>
        <p class="page-subtitle">Process book returns and collect outstanding fines</p>
      </div>
    </div>

    <div class="stat-chips">
      <div class="stat-chip">
        <span class="stat-chip-value">{{ activeRecords.length }}</span>
        <span class="stat-chip-label">Books out</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ overdueRecords.length }}</span>
        <span class="stat-chip-label">Overdue</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ recordsWithFines.length }}</span>
        <span class="stat-chip-label">Unpaid fines</span>
      </div>
    </div>

    <div v-if="activeRecords.length === 0" class="card empty-card">
      <div class="empty-state">
        <div class="empty-state-icon">📥</div>
        <p class="empty-state-text">No books to return</p>
        <p class="empty-state-sub">All borrowed books have been returned.</p>
      </div>
    </div>

    <div v-else class="return-grid">
      <div v-for="record in activeRecords" :key="record.id" class="return-card card">
        <div class="return-card-top">
          <div class="return-thumb" :style="{ background: bookColor(getBook(record.bookId)) }">
            <span class="return-thumb-letter">{{ getBook(record.bookId)?.title?.[0] }}</span>
          </div>
          <div class="return-main">
            <h4 class="return-title">{{ getBookTitle(record.bookId) }}</h4>
            <p class="return-meta">{{ getBook(record.bookId)?.uniqueCode }} · {{ getBook(record.bookId)?.section }}</p>
            <div class="return-badges">
              <span v-if="isOverdue(record)" class="badge badge-danger">Overdue by {{ borrowStore.calculateOverdueDays(record.dueDate) }}d</span>
              <span v-else-if="isDueSoon(record)" class="badge badge-warning">Due soon</span>
              <span v-else class="badge badge-success">On time</span>
              <span v-if="record.renewals > 0" class="badge badge-info">Renewed {{ record.renewals }}x</span>
            </div>
          </div>
        </div>

        <div class="return-member-row">
          <span class="member-avatar" :style="{ background: avatarColor(memberOf(record.memberId)) }">{{ initials(memberName(record.memberId)) }}</span>
          <div class="return-member-info">
            <span class="member-name">{{ getMemberName(record.memberId) }}</span>
            <span class="member-code">{{ getMemberCode(record.memberId) }}</span>
          </div>
          <div class="return-dates">
            <span>Issued {{ formatDate(record.issueDate) }}</span>
            <span class="due" :class="{ 'text-danger': isOverdue(record) }">Due {{ formatDate(record.dueDate) }}</span>
          </div>
        </div>

        <div class="return-card-foot">
          <div v-if="isOverdue(record)" class="fine-box">
            <span>Late fine</span>
            <strong>Rs. {{ borrowStore.calculateFine(record.dueDate) }}</strong>
            <small>{{ borrowStore.calculateOverdueDays(record.dueDate) }}d × Rs.{{ borrowStore.FINE_PER_DAY }}</small>
          </div>
          <div v-else class="fine-box none">
            <span>No fine</span>
          </div>
          <button class="btn btn-success" :disabled="returningId === record.id" @click="handleReturn(record)">
            <span v-if="returningId === record.id" class="btn-spinner"></span>
            {{ returningId === record.id ? 'Processing…' : 'Confirm Return' }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="recordsWithFines.length > 0" class="fines-section">
      <div class="section-head">
        <h3>💳 Outstanding Fines</h3>
        <span class="badge badge-danger">{{ recordsWithFines.length }} unpaid</span>
      </div>
      <div class="fines-list">
        <div v-for="r in recordsWithFines" :key="r.id" class="fine-item card">
          <span class="member-avatar" :style="{ background: avatarColor(memberOf(r.memberId)) }">{{ initials(memberName(r.memberId)) }}</span>
          <div class="fine-main">
            <span class="fine-book">{{ getBookTitle(r.bookId) }}</span>
            <span class="fine-member">{{ getMemberName(r.memberId) }} · returned {{ formatDate(r.returnDate) }}</span>
          </div>
          <span class="fine-amount">Rs. {{ r.fineAmount }}</span>
          <button class="btn btn-primary btn-sm" :disabled="payingFineId === r.id" @click="handlePayFine(r.id)">
            <span v-if="payingFineId === r.id" class="btn-spinner"></span>
            {{ payingFineId === r.id ? 'Paying…' : 'Pay Fine' }}
          </button>
        </div>
      </div>
    </div>

    <Modal v-if="showSuccess" title="Return Accepted" @close="showSuccess = false">
      <div class="return-success">
        <div class="success-icon">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" /><path d="M22 4L12 14.01l-3-3" /></svg>
        </div>
        <p>Book has been successfully returned.</p>
        <div v-if="lastFine > 0" class="fine-display">
          Fine collected: <strong>Rs.{{ lastFine }}</strong>
          <p style="font-size:0.8rem; margin-top: 6px; opacity: 0.8">Go to "Outstanding Fines" below to mark as paid.</p>
        </div>
        <div v-else class="no-fine">No fine applicable.</div>
        <button class="btn btn-primary" @click="showSuccess = false">OK</button>
      </div>
    </Modal>

    <Modal v-if="fineSuccess" title="Fine Paid" @close="fineSuccess = false">
      <div class="return-success">
        <div class="success-icon paid">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="1" y="4" width="22" height="16" rx="2" /><path d="M1 10h22" /></svg>
        </div>
        <p>{{ fineSuccessMsg }}</p>
        <button class="btn btn-primary" @click="fineSuccess = false">OK</button>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import Modal from '../../components/common/Modal.vue'
import { useBorrowStore } from '../../stores/borrows'
import { useLoanHelpers } from '../../composables/useLoanHelpers'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const borrowStore = useBorrowStore()
const { isOverdue, isDueSoon } = useLoanHelpers()
const { getBook, getBookTitle, getMemberName, getMemberCode, getMember } = useLookupHelpers()

const showSuccess = ref(false)
const lastFine = ref(0)
const returningId = ref(null)
const payingFineId = ref(null)
const fineSuccess = ref(false)
const fineSuccessMsg = ref('')

const activeRecords = computed(() => borrowStore.records.filter(r => r.status === 'active' || r.status === 'overdue'))
const overdueRecords = computed(() => activeRecords.value.filter(r => isOverdue(r)))

const recordsWithFines = computed(() =>
  borrowStore.records.filter(r => r.status === 'returned' && r.fineAmount > 0)
)

function memberOf(id) { return getMember(id) }
function memberName(id) { return getMemberName(id) }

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

function bookColor(book) {
  if (book?.coverColor) return book.coverColor
  const palette = ['#2563eb', '#7c3aed', '#0891b2', '#16a34a', '#d97706', '#dc2626', '#8b5cf6', '#db2777']
  let hash = 0
  const seed = book?.title || book?.uniqueCode || '?'
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0
  return palette[hash % palette.length]
}

async function handleReturn(record) {
  returningId.value = record.id
  const result = await borrowStore.returnBook(record.id)
  returningId.value = null
  if (result.success) {
    lastFine.value = result.fine
    showSuccess.value = true
  }
}

async function handlePayFine(loanId) {
  payingFineId.value = loanId
  const result = await borrowStore.payFine(loanId)
  payingFineId.value = null
  if (result.success) {
    fineSuccessMsg.value = result.message
    fineSuccess.value = true
  }
}

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}
</script>

<style scoped>
.page-subtitle { font-size: 0.9rem; color: var(--text-light); margin-top: 4px; }

.stat-chips { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 20px; }
.stat-chip {
  flex: 1; min-width: 150px;
  display: flex; flex-direction: column; gap: 2px;
  padding: 14px 18px; border-radius: var(--radius-md);
  background: var(--bg-card); border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
}
.stat-chip-value { font-size: 1.5rem; font-weight: 800; color: var(--primary); line-height: 1.1; }
.stat-chip-label { font-size: 0.78rem; color: var(--text-secondary); }

.empty-card { padding: 8px; }

.return-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 16px; }
.return-card { padding: 18px; display: flex; flex-direction: column; gap: 14px; transition: all var(--transition); }
.return-card:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); }

.return-card-top { display: flex; gap: 14px; align-items: flex-start; }
.return-thumb {
  width: 56px; height: 74px; border-radius: 6px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  box-shadow: var(--shadow-sm);
}
.return-thumb-letter { font-size: 1.3rem; font-weight: 800; color: #fff; text-shadow: 0 2px 8px rgba(0,0,0,0.25); }
.return-main { flex: 1; min-width: 0; }
.return-title { font-size: 0.95rem; font-weight: 700; }
.return-meta { font-size: 0.75rem; color: var(--text-light); margin-top: 2px; }
.return-badges { display: flex; gap: 6px; margin-top: 8px; flex-wrap: wrap; }

.return-member-row {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 12px; border-radius: var(--radius-md);
  background: var(--bg); border: 1px solid var(--border-light);
}
.member-avatar {
  width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.75rem;
}
.return-member-info { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.member-name { font-weight: 600; font-size: 0.85rem; }
.member-code { font-size: 0.7rem; color: var(--primary); font-family: monospace; }
.return-dates { display: flex; flex-direction: column; text-align: right; font-size: 0.75rem; color: var(--text-light); }
.return-dates .due { font-weight: 600; color: var(--text-secondary); }
.return-dates .due.text-danger { color: var(--danger); }

.return-card-foot { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.fine-box {
  display: flex; flex-direction: column; gap: 1px;
  padding: 8px 12px; border-radius: var(--radius);
  background: var(--danger-light); color: var(--danger);
}
.fine-box span { font-size: 0.68rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; }
.fine-box strong { font-size: 1rem; }
.fine-box small { font-size: 0.68rem; opacity: 0.8; }
.fine-box.none { background: var(--success-light); color: var(--success); }

.btn-spinner {
  display: inline-block; width: 14px; height: 14px; border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.4); border-top-color: #fff;
  animation: spin 0.8s linear infinite; margin-right: 4px; vertical-align: middle;
}
@keyframes spin { to { transform: rotate(360deg); } }

.fines-section { margin-top: 32px; }
.section-head { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.section-head h3 { font-size: 1.15rem; font-weight: 700; }
.fines-list { display: flex; flex-direction: column; gap: 10px; }
.fine-item {
  display: flex; align-items: center; gap: 12px;
  padding: 12px 16px;
}
.fine-main { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.fine-book { font-weight: 600; font-size: 0.88rem; }
.fine-member { font-size: 0.75rem; color: var(--text-light); }
.fine-amount {
  font-weight: 800; font-size: 1rem; color: var(--danger);
  background: var(--danger-light); padding: 4px 12px; border-radius: 20px;
}

.return-success { text-align: center; padding: 12px 0; }
.success-icon {
  width: 72px; height: 72px; margin: 0 auto 14px; border-radius: 50%;
  background: var(--success-light); color: var(--success);
  display: flex; align-items: center; justify-content: center;
}
.success-icon.paid { background: var(--primary-light); color: var(--primary); }
.return-success p { margin-bottom: 14px; color: var(--text-secondary); }
.fine-display {
  padding: 10px 16px; background: var(--danger-light); border-radius: var(--radius);
  font-size: 0.9rem; color: var(--danger); margin-bottom: 16px;
}
.no-fine {
  padding: 10px 16px; background: var(--success-light); border-radius: var(--radius);
  font-size: 0.9rem; color: var(--success); margin-bottom: 16px;
}

@media (max-width: 600px) {
  .stat-chips { flex-direction: column; }
  .return-grid { grid-template-columns: 1fr; }
}
</style>