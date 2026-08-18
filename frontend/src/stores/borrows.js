import { defineStore } from 'pinia'
import { ref } from 'vue'
import { useBookStore } from './books'
import { apiFetch } from '../composables/api'

const FINE_PER_DAY = 2

export const useBorrowStore = defineStore('borrows', () => {
  const bookStore = useBookStore()
  const records = ref([])
  const renewalRequests = ref([])

  const MAX_RENEWALS = 2
  const RENEWAL_DAYS = 14

  // ── Borrow Records ─────────────────────────────────────────────────────────

  async function fetchAllBorrows(skip = 0, limit = 100) {
    try {
      const response = await apiFetch(`/borrows/?skip=${skip}&limit=${limit}`)
      if (response.ok) {
        const result = await response.json()
        records.value = result.data || []
        return { total: result.total_count, page: result.page }
      }
    } catch (e) {
      console.error('Failed to fetch all borrows', e)
    }
    return { total: 0, page: 1 }
  }

  async function fetchMemberBorrows(memberId, skip = 0, limit = 100) {
    try {
      const response = await apiFetch(`/borrows/member/${memberId}?skip=${skip}&limit=${limit}`)
      if (response.ok) {
        const result = await response.json()
        records.value = result.data || []
        return { total: result.total_count, page: result.page }
      }
    } catch (e) {
      console.error('Failed to fetch member borrows', e)
    }
    return { total: 0, page: 1 }
  }

  function calculateOverdueDays(dueDate) {
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    const due = new Date(dueDate)
    due.setHours(0, 0, 0, 0)
    return Math.max(0, Math.floor((today - due) / (1000 * 60 * 60 * 24)))
  }

  function calculateFine(dueDate) {
    return calculateOverdueDays(dueDate) * FINE_PER_DAY
  }

  function updateRecordStatuses() {
    const today = new Date().toISOString().split('T')[0]
    records.value.forEach(r => {
      if (r.status === 'active' && r.dueDate && r.dueDate.split('T')[0] < today) {
        r.status = 'overdue'
      }
    })
  }

  function getMemberRecords(memberId) {
    updateRecordStatuses()
    return records.value.filter(r => r.memberId === memberId)
  }

  function getActiveRecords(memberId) {
    updateRecordStatuses()
    return records.value.filter(r => r.memberId === memberId && (r.status === 'active' || r.status === 'overdue'))
  }

  function getDueSoonRecords(memberId, days = 3) {
    updateRecordStatuses()
    const now = new Date()
    const threshold = new Date(now.getTime() + days * 24 * 60 * 60 * 1000)
    return records.value.filter(r =>
      r.memberId === memberId &&
      r.status === 'active' &&
      new Date(r.dueDate) <= threshold &&
      new Date(r.dueDate) >= now
    )
  }

  function getOverdueRecords(memberId) {
    updateRecordStatuses()
    const today = new Date().toISOString().split('T')[0]
    return records.value.filter(r =>
      r.memberId === memberId &&
      (r.status === 'overdue' || (r.status === 'active' && r.dueDate && r.dueDate.split('T')[0] < today))
    )
  }

  function getAllActiveRecords() {
    updateRecordStatuses()
    return records.value.filter(r => r.status === 'active' || r.status === 'overdue')
  }

  function getAllOverdueRecords() {
    updateRecordStatuses()
    const today = new Date().toISOString().split('T')[0]
    return records.value.filter(r => r.status === 'overdue' || (r.status === 'active' && r.dueDate && r.dueDate.split('T')[0] < today))
  }

  async function issueBook(memberId, bookId, customDueDate = null) {
    try {
      const body = { memberId, bookId }
      // Backend expects datetime string in ISO format
      if (customDueDate) body.custom_due_date = customDueDate + 'T00:00:00'
      const response = await apiFetch('/borrows/issue', {
        method: 'POST',
        body: JSON.stringify(body)
      })
      if (response.ok) {
        const record = await response.json()
        records.value.push(record)
        bookStore.updateAvailability(bookId, -1)
        return { success: true, record }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to issue book' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  async function returnBook(loanId) {
    try {
      const response = await apiFetch(`/borrows/return/${loanId}`, { method: 'POST' })
      if (response.ok) {
        const updatedRecord = await response.json()
        const idx = records.value.findIndex(r => r.id === loanId)
        if (idx !== -1) records.value[idx] = updatedRecord
        bookStore.updateAvailability(updatedRecord.bookId, 1)
        return { success: true, fine: updatedRecord.fineAmount }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to return book' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  // ── Pay Fine (Item #2) ─────────────────────────────────────────────────────

  async function payFine(loanId) {
    try {
      const response = await apiFetch(`/borrows/pay-fine/${loanId}`, { method: 'POST' })
      if (response.ok) {
        const data = await response.json()
        // Zero out fine locally for instant UI update
        const record = records.value.find(r => r.id === loanId)
        if (record) record.fineAmount = 0
        return { success: true, message: data.message }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to pay fine' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  // ── Renewals via real API (Items #3, #10, #11) ────────────────────────────

  async function fetchRenewalRequests() {
    try {
      const response = await apiFetch('/services/renewals?limit=200')
      if (response.ok) {
        const data = await response.json()
        // Merge pending from API with our local cached list (keep approved/rejected too)
        const apiPending = Array.isArray(data) ? data : []
        // Replace pending entries with fresh from API
        renewalRequests.value = [
          ...renewalRequests.value.filter(r => r.status !== 'pending'),
          ...apiPending
        ]
      }
    } catch (e) {
      console.error('Failed to fetch renewal requests', e)
    }
  }

  async function requestRenewal(loanId, memberId) {
    const record = records.value.find(r => r.id === loanId)
    if (!record) return { success: false, message: 'Invalid record' }
    if (record.status !== 'active') return { success: false, message: 'Can only renew active loans' }
    if (record.memberId !== memberId) return { success: false, message: 'Unauthorized' }
    if ((record.renewals || 0) >= MAX_RENEWALS) return { success: false, message: 'Renewal limit reached' }

    const existing = renewalRequests.value.find(r => r.loanId === loanId && r.status === 'pending')
    if (existing) return { success: false, message: 'Renewal request already pending' }

    try {
      const response = await apiFetch('/services/renewals/request', {
        method: 'POST',
        body: JSON.stringify({ loanId, memberId, bookId: record.bookId })
      })
      if (response.ok) {
        const newRequest = await response.json()
        renewalRequests.value.push(newRequest)
        return { success: true, request: newRequest }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to request renewal' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  async function approveRenewal(requestId, customDueDate = null) {
    try {
      const body = customDueDate ? { custom_due_date: customDueDate + 'T00:00:00' } : {}
      const response = await apiFetch(`/services/renewals/${requestId}/approve`, {
        method: 'PUT',
        body: JSON.stringify(body)
      })
      if (response.ok) {
        const updated = await response.json()
        const idx = renewalRequests.value.findIndex(r => r.id === requestId)
        if (idx !== -1) renewalRequests.value[idx] = updated

        // Update borrow record due date locally
        const borrowRecord = records.value.find(r => r.id === updated.loanId)
        if (borrowRecord) {
          borrowRecord.dueDate = updated.requestedDueDate
          borrowRecord.renewals = (borrowRecord.renewals || 0) + 1
        }
        return { success: true }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to approve renewal' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  async function rejectRenewal(requestId, reason = '') {
    try {
      const response = await apiFetch(`/services/renewals/${requestId}/reject`, {
        method: 'PUT',
        body: JSON.stringify({ rejectionReason: reason || 'Rejected by admin' })
      })
      if (response.ok) {
        const updated = await response.json()
        const idx = renewalRequests.value.findIndex(r => r.id === requestId)
        if (idx !== -1) renewalRequests.value[idx] = updated
        return { success: true }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to reject renewal' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  function getPendingRenewals() {
    return renewalRequests.value.filter(r => r.status === 'pending')
  }

  function getMemberRenewalRequests(memberId) {
    return renewalRequests.value.filter(r => r.memberId === memberId)
  }

  function canRenew(loanId) {
    const record = records.value.find(r => r.id === loanId)
    if (!record || record.status !== 'active') return false
    return (record.renewals || 0) < MAX_RENEWALS
  }

  return {
    records, renewalRequests, MAX_RENEWALS, RENEWAL_DAYS, FINE_PER_DAY,
    calculateOverdueDays, calculateFine,
    fetchAllBorrows, fetchMemberBorrows,
    getMemberRecords, getActiveRecords, getDueSoonRecords, getOverdueRecords,
    getAllActiveRecords, getAllOverdueRecords,
    issueBook, returnBook, payFine,
    fetchRenewalRequests,
    requestRenewal, approveRenewal, rejectRenewal,
    getPendingRenewals, getMemberRenewalRequests, canRenew,
  }
})
