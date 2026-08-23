<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Renew Book</h2>
    </div>
    <div v-if="eligibleRecords.length === 0 && allRenewalRequests.length === 0" class="card">
      <div class="empty-state">
        <div class="empty-state-icon">🔄</div>
        <p class="empty-state-text">No books eligible for renewal</p>
        <p class="empty-state-sub">Only active (non-overdue) books can be renewed. Max {{ borrowStore.MAX_RENEWALS }} renewals per loan.</p>
      </div>
    </div>

    <div v-if="eligibleRecords.length > 0" class="renew-section">
      <h2 style="font-size: 1.15rem; margin-bottom: 16px;">Eligible for Renewal</h2>
      <div class="renew-list">
        <div v-for="record in eligibleRecords" :key="record.id" class="renew-item card">
          <div class="renew-info">
            <div class="renew-thumb" :style="{ background: bookColor(getBook(record.bookId)) }">
              {{ getBook(record.bookId)?.title?.[0] }}
            </div>
            <div class="renew-details">
              <h4>{{ getBook(record.bookId)?.title }}</h4>
              <p class="renew-meta">{{ getBook(record.bookId)?.uniqueCode }} · {{ getBook(record.bookId)?.section }}</p>
              <p class="renew-dates">
                Due: {{ formatDate(record.dueDate) }} · Renewals: {{ record.renewals || 0 }} / {{ borrowStore.MAX_RENEWALS }}
              </p>
              <p class="renew-ext">Extension: +{{ borrowStore.RENEWAL_DAYS }} days</p>
            </div>
          </div>
          <div class="renew-action">
            <button
              class="btn btn-primary btn-sm"
              :disabled="!borrowStore.canRenew(record.id) || hasPendingRequest(record.id) || submittingId === record.id"
              @click="handleRenew(record.id)"
            >
              <span v-if="submittingId === record.id">⏳ Requesting...</span>
              <span v-else-if="hasPendingRequest(record.id)">⏳ Pending Review</span>
              <span v-else>🔄 Request Renewal</span>
            </button>
            <span v-if="!borrowStore.canRenew(record.id)" class="limit-text">Limit reached</span>
            <span v-if="renewError[record.id]" class="error-text">{{ renewError[record.id] }}</span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="allRenewalRequests.length > 0" class="renew-section" style="margin-top: 32px;">
      <h2 style="font-size: 1.15rem; margin-bottom: 16px;">My Renewal Requests</h2>
      <div class="card">
        <div class="table-container">
          <table>
            <thead>
              <tr><th>Book</th><th>Requested</th><th>New Due Date</th><th>Status</th><th>Reason</th></tr>
            </thead>
            <tbody>
              <tr v-for="r in allRenewalRequests" :key="r.id">
                <td class="font-medium">{{ getBookTitle(r.bookId) }}</td>
                <td>{{ formatDate(r.requestDate) }}</td>
                <td>{{ formatDate(r.requestedDueDate) }}</td>
                <td>
                  <span class="badge" :class="statusClass(r.status)">{{ r.status }}</span>
                </td>
                <td class="text-secondary">{{ r.rejectionReason || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBorrowStore } from '../../stores/borrows'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const borrowStore = useBorrowStore()
const { getBook, getBookTitle } = useLookupHelpers()

const userId = computed(() => auth.currentUser?.id)
const submittingId = ref(null)
const renewError = ref({})

const eligibleRecords = computed(() => borrowStore.getActiveRecords(userId.value).filter(r => r.status === 'active'))
const allRenewalRequests = computed(() => [...borrowStore.getMemberRenewalRequests(userId.value)].reverse())

function hasPendingRequest(loanId) {
  return borrowStore.renewalRequests.some(r => r.loanId === loanId && r.status === 'pending')
}
function statusClass(status) {
  return { approved: 'badge-success', rejected: 'badge-danger', pending: 'badge-warning' }[status] || 'badge-info'
}

async function handleRenew(loanId) {
  submittingId.value = loanId
  renewError.value[loanId] = ''
  const result = await borrowStore.requestRenewal(loanId, userId.value)
  if (!result.success) {
    renewError.value[loanId] = result.message
  }
  submittingId.value = null
}

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}

function bookColor(book) {
  if (book?.coverColor) return book.coverColor
  const palette = ['#2563eb', '#7c3aed', '#0891b2', '#16a34a', '#d97706', '#dc2626', '#8b5cf6', '#db2777']
  let hash = 0
  const seed = book?.title || book?.uniqueCode || '?'
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0
  return palette[hash % palette.length]
}
</script>

<style scoped>
.renew-list { display: flex; flex-direction: column; gap: 12px; }
.renew-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 18px 20px; gap: 16px; flex-wrap: wrap;
}
.renew-info { display: flex; align-items: flex-start; gap: 14px; flex: 1; }
.renew-thumb {
  width: 44px; height: 56px; border-radius: 4px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 1rem; flex-shrink: 0;
}
.renew-details h4 { font-weight: 600; font-size: 0.95rem; }
.renew-meta { font-size: 0.78rem; color: var(--text-light); margin-top: 2px; }
.renew-dates { font-size: 0.82rem; color: var(--text-secondary); margin-top: 4px; }
.renew-ext { font-size: 0.78rem; color: var(--success); margin-top: 2px; font-weight: 500; }
.renew-action { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }
.limit-text { font-size: 0.72rem; color: var(--text-light); }
.error-text { font-size: 0.72rem; color: var(--danger); }
.font-medium { font-weight: 500; }
.text-secondary { color: var(--text-secondary); font-size: 0.82rem; }
</style>
