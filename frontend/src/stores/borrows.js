import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useBookStore } from './books'
import { apiFetch } from '../composables/api'

const RENEWAL_STORAGE_KEY = 'renewalRequests'
const RESERVATION_KEY = 'bookReservations'
const FINE_PER_DAY = 2

const defaultRenewals = []

export const useBorrowStore = defineStore('borrows', () => {
  const bookStore = useBookStore()
  const records = ref([])
  
  // Keep renewals and reservations in local storage as backend doesn't support them yet
  const renewalRequests = ref(JSON.parse(localStorage.getItem(RENEWAL_STORAGE_KEY)) || defaultRenewals)
  const reservations = ref(JSON.parse(localStorage.getItem(RESERVATION_KEY)) || [])

  const MAX_RENEWALS = 2
  const RENEWAL_DAYS = 14
  const LOAN_PERIOD_DAYS = 14

  function persistLocal() {
    localStorage.setItem(RENEWAL_STORAGE_KEY, JSON.stringify(renewalRequests.value))
    localStorage.setItem(RESERVATION_KEY, JSON.stringify(reservations.value))
  }

  function applyLocalRenewals(data) {
    return data.map(record => {
      const approvedRenewals = renewalRequests.value.filter(r => r.loanId === record.id && r.status === 'approved')
      if (approvedRenewals.length > 0) {
        record.renewals = (record.renewals || 0) + approvedRenewals.length
        
        const latestDate = approvedRenewals.reduce((latest, current) => {
          return new Date(current.requestedDueDate) > new Date(latest) ? current.requestedDueDate : latest
        }, record.dueDate)
        
        record.dueDate = latestDate
      }
      return record
    })
  }

  async function fetchAllBorrows() {
    try {
      const response = await apiFetch('/borrows/?limit=1000')
      if (response.ok) {
        const result = await response.json()
        records.value = applyLocalRenewals(result.data || [])
      }
    } catch (e) {
      console.error("Failed to fetch all borrows", e)
    }
  }

  async function fetchMemberBorrows(memberId) {
    try {
      const response = await apiFetch(`/borrows/member/${memberId}?limit=1000`)
      if (response.ok) {
        const result = await response.json()
        records.value = applyLocalRenewals(result.data || [])
      }
    } catch (e) {
      console.error("Failed to fetch member borrows", e)
    }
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
      // Backend handles status, but we update locally for immediate UI reflection if needed
      // Actually backend status is authoritative, so we don't strictly need to mutate it here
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

  async function issueBook(memberId, bookId) {
    try {
      const response = await apiFetch('/borrows/issue', {
        method: 'POST',
        body: JSON.stringify({ memberId, bookId })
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
      const response = await apiFetch(`/borrows/return/${loanId}`, {
        method: 'POST'
      })
      if (response.ok) {
        const updatedRecord = await response.json()
        const idx = records.value.findIndex(r => r.id === loanId)
        if (idx !== -1) records.value[idx] = updatedRecord
        bookStore.updateAvailability(updatedRecord.bookId, 1)
        
        // Handle local reservations cleanup
        reservations.value = reservations.value.filter(r => r.bookId !== updatedRecord.bookId)
        persistLocal()

        return { success: true, fine: updatedRecord.fineAmount }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to return book' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  // --- Local mock implementations for Renewals and Reservations (Not in backend API yet) ---
  
  function requestRenewal(loanId, memberId) {
    const record = records.value.find(r => r.id === loanId)
    if (!record) return { success: false, message: 'Invalid record' }
    if (record.status !== 'active') return { success: false, message: 'Can only renew active loans' }
    if (record.memberId !== memberId) return { success: false, message: 'Unauthorized' }
    if (record.renewals >= MAX_RENEWALS) return { success: false, message: `Renewal limit reached` }

    const existing = renewalRequests.value.find(r => r.loanId === loanId && r.status === 'pending')
    if (existing) return { success: false, message: 'Renewal request already pending' }

    const currentDue = new Date(record.dueDate)
    currentDue.setDate(currentDue.getDate() + RENEWAL_DAYS)

    const request = {
      id: Date.now(),
      loanId,
      memberId,
      bookId: record.bookId,
      requestDate: new Date().toISOString().split('T')[0],
      status: 'pending',
      requestedDueDate: currentDue.toISOString().split('T')[0],
      rejectionReason: '',
    }
    renewalRequests.value.push(request)
    persistLocal()
    return { success: true, request }
  }

  function approveRenewal(requestId) {
    const request = renewalRequests.value.find(r => r.id === requestId)
    if (!request || request.status !== 'pending') return { success: false }

    const record = records.value.find(r => r.id === request.loanId)
    if (!record) return { success: false }

    record.dueDate = request.requestedDueDate
    record.renewals = (record.renewals || 0) + 1
    request.status = 'approved'
    persistLocal()

    return { success: true }
  }

  function rejectRenewal(requestId, reason = '') {
    const request = renewalRequests.value.find(r => r.id === requestId)
    if (!request || request.status !== 'pending') return { success: false }
    request.status = 'rejected'
    request.rejectionReason = reason || 'Rejected by admin'
    persistLocal()
    return { success: true }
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

  function reserveBook(memberId, bookId) {
    const existing = reservations.value.find(r => r.bookId === bookId && r.memberId === memberId)
    if (existing) return { success: false, message: 'Already reserved' }
    reservations.value.push({
      id: Date.now(),
      bookId,
      memberId,
      date: new Date().toISOString().split('T')[0],
    })
    persistLocal()
    return { success: true }
  }

  return {
    records, renewalRequests, reservations, MAX_RENEWALS, RENEWAL_DAYS, LOAN_PERIOD_DAYS, FINE_PER_DAY,
    calculateOverdueDays, calculateFine, fetchAllBorrows, fetchMemberBorrows,
    getMemberRecords, getActiveRecords, getDueSoonRecords, getOverdueRecords,
    getAllActiveRecords, getAllOverdueRecords,
    issueBook, returnBook, requestRenewal, approveRenewal, rejectRenewal,
    getPendingRenewals, getMemberRenewalRequests, canRenew, reserveBook,
  }
})
