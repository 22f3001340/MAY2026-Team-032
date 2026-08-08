import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useBorrowStore } from './borrows'
import { useBookStore } from './books'
import { useAuthStore } from './auth'
import { useActivityLogStore } from './activityLog'

const STORAGE_KEY = 'libraryNotifications'

export const useNotificationStore = defineStore('notifications', () => {
  const notifications = ref(JSON.parse(localStorage.getItem(STORAGE_KEY)) || [])

  function persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(notifications.value))
  }

  function addNotification(memberId, bookId, type, message) {
    if (type !== 'manual_reminder') {
      const existing = notifications.value.find(
        n => n.memberId === memberId && n.bookId === bookId && n.type === type && !n.readStatus
      )
      if (existing) return
    }

    const notification = {
      id: Date.now() + Math.random(),
      memberId,
      bookId,
      type,
      message,
      sentAt: new Date().toISOString(),
      readStatus: false,
    }
    notifications.value.unshift(notification)
    persist()
  }

  function sendManualReminder(memberId, bookId, memberName, bookTitle) {
    addNotification(memberId, bookId, 'manual_reminder', `Reminder: "${bookTitle}" needs to be returned. Please return it at the earliest.`)
    const activityLog = useActivityLogStore()
    const bookStore = useBookStore()
    const book = bookStore.getBook(bookId)
    const authStore = useAuthStore()
    const member = authStore.getMember(memberId)
    activityLog.addLog('reminder_sent', bookTitle, book?.uniqueCode || '', memberName, member?.memberCode || '', 'Reminder sent')
  }

  function getLastReminderTime(memberId, bookId) {
    const reminders = notifications.value.filter(
      n => n.memberId === memberId && n.bookId === bookId && n.type === 'manual_reminder'
    )
    return reminders.length > 0 ? reminders[0].sentAt : null
  }

  function getMemberNotifications(memberId) {
    return notifications.value.filter(n => n.memberId === memberId)
  }

  function getUnreadCount(memberId) {
    return notifications.value.filter(n => n.memberId === memberId && !n.readStatus).length
  }

  function markAsRead(notificationId) {
    const n = notifications.value.find(n => n.id === notificationId)
    if (n) {
      n.readStatus = true
      persist()
    }
  }

  function markAllAsRead(memberId) {
    notifications.value.forEach(n => {
      if (n.memberId === memberId) n.readStatus = true
    })
    persist()
  }

  function runDueSoonCheck() {
    const borrowStore = useBorrowStore()
    const bookStore = useBookStore()
    const today = new Date()

    borrowStore.records.forEach(record => {
      if (record.status !== 'active' && record.status !== 'overdue') return

      const dueDate = new Date(record.dueDate)
      const diffDays = Math.floor((dueDate - today) / (1000 * 60 * 60 * 24))
      const book = bookStore.getBook(record.bookId)
      const bookTitle = book ? book.title : 'Unknown Book'

      if (diffDays === 2) {
        addNotification(
          record.memberId,
          record.bookId,
          'due_soon',
          `"${bookTitle}" is due in 2 days (${record.dueDate})`
        )
      }

      if (diffDays < 0) {
        addNotification(
          record.memberId,
          record.bookId,
          'overdue',
          `"${bookTitle}" is overdue by ${Math.abs(diffDays)} days! Fine: Rs.${Math.abs(diffDays) * 2}`
        )
      }
    })
  }

  return { notifications, addNotification, sendManualReminder, getLastReminderTime, getMemberNotifications, getUnreadCount, markAsRead, markAllAsRead, runDueSoonCheck }
})
