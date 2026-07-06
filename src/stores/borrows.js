import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useBookStore } from './books'
import { useAuthStore } from './auth'
import { useActivityLogStore } from './activityLog'

const STORAGE_KEY = 'borrowRecords'
const RENEWAL_STORAGE_KEY = 'renewalRequests'
const RESERVATION_KEY = 'bookReservations'
const FINE_PER_DAY = 2

const defaultRecords = [
  { id: 1, memberId: 2, bookId: 1, issueDate: '2026-06-15', dueDate: '2026-07-01', returnDate: null, fineAmount: 0, status: 'active', renewals: 0 },
  { id: 2, memberId: 3, bookId: 3, issueDate: '2026-06-20', dueDate: '2026-07-05', returnDate: null, fineAmount: 0, status: 'active', renewals: 0 },
  { id: 3, memberId: 2, bookId: 6, issueDate: '2026-05-10', dueDate: '2026-05-25', returnDate: '2026-05-23', fineAmount: 0, status: 'returned', renewals: 0 },
  { id: 4, memberId: 4, bookId: 10, issueDate: '2026-06-25', dueDate: '2026-07-10', returnDate: null, fineAmount: 0, status: 'active', renewals: 1 },
  { id: 5, memberId: 5, bookId: 11, issueDate: '2026-06-01', dueDate: '2026-06-15', returnDate: null, fineAmount: 0, status: 'overdue', renewals: 0 },
  { id: 6, memberId: 3, bookId: 7, issueDate: '2026-05-20', dueDate: '2026-06-03', returnDate: '2026-06-01', fineAmount: 0, status: 'returned', renewals: 0 },
  { id: 7, memberId: 2, bookId: 12, issueDate: '2026-06-28', dueDate: '2026-07-12', returnDate: null, fineAmount: 0, status: 'active', renewals: 0 },
]

const defaultRenewals = [
  { id: 1, loanId: 4, memberId: 4, bookId: 10, requestDate: '2026-07-01', status: 'pending', requestedDueDate: '2026-07-24', rejectionReason: '' },
]

export const useBorrowStore = defineStore('borrows', () => {
  const bookStore = useBookStore()
  const records = ref(JSON.parse(localStorage.getItem(STORAGE_KEY)) || defaultRecords)
  const renewalRequests = ref(JSON.parse(localStorage.getItem(RENEWAL_STORAGE_KEY)) || defaultRenewals)
  const reservations = ref(JSON.parse(localStorage.getItem(RESERVATION_KEY)) || [])

  const MAX_RENEWALS = 2
  const RENEWAL_DAYS = 14
  const LOAN_PERIOD_DAYS = 14

  function persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(records.value))
    localStorage.setItem(RENEWAL_STORAGE_KEY, JSON.stringify(renewalRequests.value))
    localStorage.setItem(RESERVATION_KEY, JSON.stringify(reservations.value))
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
      if (r.status === 'active' && r.dueDate < today) {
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
      (r.status === 'overdue' || (r.status === 'active' && r.dueDate < today))
    )
  }

  function getAllActiveRecords() {
    updateRecordStatuses()
    return records.value.filter(r => r.status === 'active' || r.status === 'overdue')
  }

  function getAllOverdueRecords() {
    updateRecordStatuses()
    const today = new Date().toISOString().split('T')[0]
    return records.value.filter(r => r.status === 'overdue' || (r.status === 'active' && r.dueDate < today))
  }

  function issueBook(memberId, bookId) {
    const book = bookStore.getBook(bookId)
    if (!book || book.availableCopies <= 0) return { success: false, message: 'Book not available' }

    const today = new Date()
    const due = new Date(today)
    due.setDate(due.getDate() + LOAN_PERIOD_DAYS)

    const record = {
      id: Date.now(),
      memberId,
      bookId,
      issueDate: today.toISOString().split('T')[0],
      dueDate: due.toISOString().split('T')[0],
      returnDate: null,
      fineAmount: 0,
      status: 'active',
      renewals: 0,
    }
    records.value.push(record)
    bookStore.updateAvailability(bookId, -1)
    persist()

    const authStore = useAuthStore()
    const activityLog = useActivityLogStore()
    const member = authStore.getMember(memberId)
    activityLog.addLog('issued', book.title, book.uniqueCode, member?.name || '', member?.memberCode || '', `Due: ${record.dueDate}`)

    return { success: true, record }
  }

  function returnBook(loanId) {
    const record = records.value.find(r => r.id === loanId)
    if (!record || (record.status !== 'active' && record.status !== 'overdue')) return { success: false, message: 'Invalid record' }

    const today = new Date().toISOString().split('T')[0]
    record.returnDate = today
    record.fineAmount = calculateFine(record.dueDate)
    record.status = 'returned'
    bookStore.updateAvailability(record.bookId, 1)

    reservations.value = reservations.value.filter(r => r.bookId !== record.bookId)
    persist()

    const authStore = useAuthStore()
    const activityLog = useActivityLogStore()
    const book = bookStore.getBook(record.bookId)
    const member = authStore.getMember(record.memberId)
    activityLog.addLog('returned', book?.title || '', book?.uniqueCode || '', member?.name || '', member?.memberCode || '', `Fine: Rs.${record.fineAmount}`)

    return { success: true, fine: record.fineAmount }
  }

  function requestRenewal(loanId, memberId) {
    const record = records.value.find(r => r.id === loanId)
    if (!record) return { success: false, message: 'Invalid record' }
    if (record.status !== 'active') return { success: false, message: 'Can only renew active loans' }
    if (record.memberId !== memberId) return { success: false, message: 'Unauthorized' }
    if (record.renewals >= MAX_RENEWALS) return { success: false, message: `Renewal limit reached (max ${MAX_RENEWALS} renewals)` }

    const existing = renewalRequests.value.find(r => r.loanId === loanId && r.status === 'pending')
    if (existing) return { success: false, message: 'Renewal request already pending' }

    const isReserved = reservations.value.some(r => r.bookId === record.bookId && r.memberId !== memberId)
    if (isReserved) return { success: false, message: 'Book is reserved by another member' }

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
    persist()
    return { success: true, request }
  }

  function approveRenewal(requestId) {
    const request = renewalRequests.value.find(r => r.id === requestId)
    if (!request || request.status !== 'pending') return { success: false }

    const record = records.value.find(r => r.id === request.loanId)
    if (!record) return { success: false }

    const isReserved = reservations.value.some(r => r.bookId === record.bookId && r.memberId !== record.memberId)
    if (isReserved) {
      request.status = 'rejected'
      request.rejectionReason = 'Book is reserved by another member'
      persist()
      return { success: false, message: 'Book is reserved' }
    }

    if (record.renewals >= MAX_RENEWALS) {
      request.status = 'rejected'
      request.rejectionReason = `Renewal limit reached (${MAX_RENEWALS})`
      persist()
      return { success: false, message: 'Renewal limit reached' }
    }

    record.dueDate = request.requestedDueDate
    record.renewals += 1
    request.status = 'approved'
    persist()

    const authStore = useAuthStore()
    const activityLog = useActivityLogStore()
    const book = bookStore.getBook(record.bookId)
    const member = authStore.getMember(record.memberId)
    activityLog.addLog('renewed', book?.title || '', book?.uniqueCode || '', member?.name || '', member?.memberCode || '', `Extended to ${request.requestedDueDate}`)

    return { success: true }
  }

  function rejectRenewal(requestId, reason = '') {
    const request = renewalRequests.value.find(r => r.id === requestId)
    if (!request || request.status !== 'pending') return { success: false }
    request.status = 'rejected'
    request.rejectionReason = reason || 'Rejected by admin'
    persist()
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
    return record.renewals < MAX_RENEWALS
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
    persist()
    return { success: true }
  }

  return {
    records, renewalRequests, reservations, MAX_RENEWALS, RENEWAL_DAYS, LOAN_PERIOD_DAYS, FINE_PER_DAY,
    calculateOverdueDays, calculateFine,
    getMemberRecords, getActiveRecords, getDueSoonRecords, getOverdueRecords,
    getAllActiveRecords, getAllOverdueRecords,
    issueBook, returnBook, requestRenewal, approveRenewal, rejectRenewal,
    getPendingRenewals, getMemberRenewalRequests, canRenew, reserveBook,
  }
})
