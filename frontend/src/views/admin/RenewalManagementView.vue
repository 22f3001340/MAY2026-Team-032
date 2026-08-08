<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Pending Renewals</h2>
      <span v-if="pendingRenewals.length" class="badge badge-warning">{{ pendingRenewals.length }} pending</span>
    </div>

    <div v-if="pendingRenewals.length === 0" class="card">
      <div class="empty-state">
        <div class="empty-state-icon">🔄</div>
        <p class="empty-state-text">No pending renewal requests</p>
      </div>
    </div>

    <div v-else class="renewal-list">
      <div v-for="request in pendingRenewals" :key="request.id" class="renewal-item card">
        <div class="renewal-info">
          <div class="renewal-thumb" :style="{ background: getBook(request.bookId)?.coverColor }">
            {{ getBook(request.bookId)?.title?.[0] }}
          </div>
          <div class="renewal-details">
            <h4>{{ getBook(request.bookId)?.title }}</h4>
            <p class="renewal-meta">{{ getBook(request.bookId)?.uniqueCode }} · {{ getBook(request.bookId)?.section }}</p>
            <p class="renewal-member">Requested by: <strong>{{ getMemberName(request.memberId) }}</strong> ({{ getMemberCode(request.memberId) }})</p>
            <div class="renewal-dates">
              <span>Current due: <strong>{{ getRecord(request.loanId)?.dueDate }}</strong></span>
              <span class="arrow">→</span>
              <span>New due: <strong>{{ request.requestedDueDate }}</strong></span>
            </div>
            <div class="renewal-stats">
              <span>Renewals used: {{ getRecord(request.loanId)?.renewals }} / {{ borrowStore.MAX_RENEWALS }}</span>
              <span>Request date: {{ request.requestDate }}</span>
            </div>
          </div>
        </div>
        <div class="renewal-actions">
          <button class="btn btn-success btn-sm" @click="handleApprove(request.id)">✓ Approve</button>
          <button class="btn btn-danger btn-sm" @click="openRejectModal(request)">✕ Reject</button>
        </div>
      </div>
    </div>

    <div v-if="processedRequests.length > 0" style="margin-top: 32px;">
      <h2 style="font-size: 1.15rem; margin-bottom: 16px;">Processed Requests</h2>
      <div class="card">
        <div class="table-container">
          <table>
            <thead>
              <tr><th>Book</th><th>Member</th><th>Requested</th><th>New Due</th><th>Status</th><th>Reason</th></tr>
            </thead>
            <tbody>
              <tr v-for="r in processedRequests" :key="r.id">
                <td class="font-medium">{{ getBookTitle(r.bookId) }}</td>
                <td>{{ getMemberName(r.memberId) }}</td>
                <td>{{ r.requestDate }}</td>
                <td>{{ r.requestedDueDate }}</td>
                <td>
                  <span class="badge" :class="r.status === 'approved' ? 'badge-success' : 'badge-danger'">{{ r.status }}</span>
                </td>
                <td class="text-secondary">{{ r.rejectionReason || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <Modal v-if="showRejectModal" title="Reject Renewal" @close="showRejectModal = false">
      <div class="reject-form">
        <p>Reject renewal for <strong>{{ getBook(rejectRequest?.bookId)?.title }}</strong>?</p>
        <div class="form-group" style="margin-top: 12px;">
          <label class="form-label">Rejection Reason</label>
          <select v-model="rejectReason" class="form-select">
            <option value="">Select reason...</option>
            <option value="Book is reserved by another member">Book is reserved</option>
            <option value="Renewal limit reached">Renewal limit reached</option>
            <option value="Book needed for another member">Book needed for others</option>
            <option value="Other">Other</option>
          </select>
        </div>
        <div class="reject-actions">
          <button class="btn btn-outline" @click="showRejectModal = false">Cancel</button>
          <button class="btn btn-danger" @click="confirmReject">Reject</button>
        </div>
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
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const { getBook, getBookTitle, getMemberName, getMemberCode, getRecord } = useLookupHelpers()

const showRejectModal = ref(false)
const rejectRequest = ref(null)
const rejectReason = ref('')

const pendingRenewals = computed(() => borrowStore.getPendingRenewals())
const processedRequests = computed(() => borrowStore.renewalRequests.filter(r => r.status !== 'pending'))

function handleApprove(requestId) { borrowStore.approveRenewal(requestId) }
function openRejectModal(request) { rejectRequest.value = request; rejectReason.value = ''; showRejectModal.value = true }
function confirmReject() {
  if (rejectReason.value) { borrowStore.rejectRenewal(rejectRequest.value.id, rejectReason.value); showRejectModal.value = false }
}
</script>

<style scoped>
.renewal-list { display: flex; flex-direction: column; gap: 12px; }
.renewal-item {
  display: flex; align-items: flex-start; justify-content: space-between;
  padding: 18px 20px; gap: 16px; flex-wrap: wrap;
}
.renewal-info { display: flex; align-items: flex-start; gap: 14px; flex: 1; }
.renewal-thumb {
  width: 44px; height: 56px; border-radius: 4px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 1rem; flex-shrink: 0;
}
.renewal-details h4 { font-weight: 600; font-size: 0.95rem; }
.renewal-meta { font-size: 0.75rem; color: var(--text-light); margin-top: 2px; }
.renewal-member { font-size: 0.82rem; color: var(--text-secondary); margin-top: 4px; }
.renewal-dates { display: flex; align-items: center; gap: 8px; font-size: 0.85rem; margin-top: 6px; }
.arrow { color: var(--text-light); }
.renewal-stats { display: flex; gap: 16px; font-size: 0.75rem; color: var(--text-light); margin-top: 4px; }
.renewal-actions { display: flex; gap: 8px; }
.reject-form { padding: 8px 0; }
.reject-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
.font-medium { font-weight: 500; }
.text-secondary { color: var(--text-secondary); font-size: 0.82rem; }
</style>
