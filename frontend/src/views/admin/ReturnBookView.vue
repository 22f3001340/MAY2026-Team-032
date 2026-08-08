<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Return Book</h2>
    </div>
    <div v-if="activeRecords.length === 0" class="card">
      <div class="empty-state">
        <div class="empty-state-icon">📥</div>
        <p class="empty-state-text">No books to return</p>
        <p class="empty-state-sub">All borrowed books have been returned.</p>
      </div>
    </div>

    <div v-else class="return-list">
      <div v-for="record in activeRecords" :key="record.id" class="return-item card">
        <div class="return-info">
          <div class="return-thumb" :style="{ background: getBook(record.bookId)?.coverColor }">
            {{ getBook(record.bookId)?.title?.[0] }}
          </div>
          <div class="return-details">
            <h4 class="return-title">{{ getBook(record.bookId)?.title }}</h4>
            <p class="return-meta">Code: {{ getBook(record.bookId)?.uniqueCode }} · {{ getBook(record.bookId)?.section }}</p>
            <p class="return-member">Borrowed by: <strong>{{ getMemberName(record.memberId) }}</strong> ({{ getMemberCode(record.memberId) }})</p>
            <p class="return-dates">Issued: {{ formatDate(record.issueDate) }} · Due: {{ formatDate(record.dueDate) }}</p>
            <div class="return-badges">
              <span v-if="isOverdue(record)" class="badge badge-danger">
                Overdue by {{ borrowStore.calculateOverdueDays(record.dueDate) }} days
              </span>
              <span v-if="isDueSoon(record)" class="badge badge-warning">Due Soon</span>
              <span v-if="record.renewals > 0" class="badge badge-info">Renewed {{ record.renewals }}x</span>
            </div>
            <div v-if="isOverdue(record)" class="fine-info">
              Fine: <strong>Rs.{{ borrowStore.calculateFine(record.dueDate) }}</strong>
              ({{ borrowStore.calculateOverdueDays(record.dueDate) }} days × Rs.{{ borrowStore.FINE_PER_DAY }}/day)
            </div>
          </div>
        </div>
        <div class="return-actions">
          <button class="btn btn-success" @click="handleReturn(record)">
            📥 Confirm Return
          </button>
        </div>
      </div>
    </div>

    <Modal v-if="showSuccess" title="Return Accepted" @close="showSuccess = false">
      <div class="return-success">
        <div class="return-success-icon">✅</div>
        <p>Book has been successfully returned.</p>
        <div v-if="lastFine > 0" class="fine-display">
          Fine collected: <strong>Rs.{{ lastFine }}</strong>
        </div>
        <div v-else class="no-fine">No fine applicable.</div>
        <button class="btn btn-primary" @click="showSuccess = false">OK</button>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import Modal from '../../components/common/Modal.vue'
import { useAuthStore } from '../../stores/auth'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'
import { useLoanHelpers } from '../../composables/useLoanHelpers'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const { isOverdue, isDueSoon } = useLoanHelpers()
const { getBook, getMemberName, getMemberCode } = useLookupHelpers()

const showSuccess = ref(false)
const lastFine = ref(0)

const activeRecords = computed(() => borrowStore.records.filter(r => r.status === 'active' || r.status === 'overdue'))

function handleReturn(record) {
  const result = borrowStore.returnBook(record.id)
  if (result.success) {
    lastFine.value = result.fine
    showSuccess.value = true
  }
}

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}
</script>

<style scoped>
.return-list { display: flex; flex-direction: column; gap: 12px; }
.return-item {
  display: flex; align-items: flex-start; justify-content: space-between;
  padding: 18px 20px; gap: 16px; flex-wrap: wrap;
}
.return-info { display: flex; align-items: flex-start; gap: 14px; flex: 1; }
.return-thumb {
  width: 48px; height: 60px; border-radius: 4px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 1rem; flex-shrink: 0;
}
.return-title { font-weight: 600; font-size: 0.95rem; }
.return-meta { font-size: 0.78rem; color: var(--text-light); margin-top: 2px; }
.return-member { font-size: 0.82rem; color: var(--text-secondary); margin-top: 4px; }
.return-dates { font-size: 0.78rem; color: var(--text-light); margin-top: 2px; }
.return-badges { display: flex; gap: 6px; margin-top: 6px; flex-wrap: wrap; }
.fine-info {
  margin-top: 8px; padding: 8px 12px; background: var(--danger-light);
  border-radius: var(--radius); font-size: 0.82rem; color: var(--danger);
}
.return-actions { padding-top: 4px; }
.return-success { text-align: center; padding: 12px 0; }
.return-success-icon { font-size: 2.5rem; margin-bottom: 12px; }
.return-success p { margin-bottom: 12px; color: var(--text-secondary); }
.fine-display {
  padding: 10px 16px; background: var(--danger-light); border-radius: var(--radius);
  font-size: 0.9rem; color: var(--danger); margin-bottom: 16px;
}
.no-fine {
  padding: 10px 16px; background: var(--success-light); border-radius: var(--radius);
  font-size: 0.9rem; color: var(--success); margin-bottom: 16px;
}
</style>
