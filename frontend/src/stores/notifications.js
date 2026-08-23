import { defineStore } from 'pinia'
import { ref } from 'vue'
import { apiFetch } from '../composables/api'

export const useNotificationStore = defineStore('notifications', () => {
  const notifications = ref([])

  // ── Real API (Item #4) ──────────────────────────────────────────────────────

  async function fetchMemberNotifications(memberId) {
    try {
      const response = await apiFetch(`/services/notifications/member/${memberId}`)
      if (response.ok) {
        notifications.value = await response.json()
      }
    } catch (e) {
      console.error('Failed to fetch notifications', e)
    }
  }

  async function markAsRead(notificationId) {
    try {
      const response = await apiFetch(`/services/notifications/${notificationId}/read`, { method: 'PUT' })
      if (response.ok) {
        const updated = await response.json()
        const idx = notifications.value.findIndex(n => n.id === notificationId)
        if (idx !== -1) notifications.value[idx] = updated
      }
    } catch (e) {
      // Optimistic update fallback
      const n = notifications.value.find(n => n.id === notificationId)
      if (n) n.readStatus = true
    }
  }

  async function markAllAsRead(memberId) {
    // Mark each unread notification one by one
    const unread = notifications.value.filter(n => n.memberId === memberId && !n.readStatus)
    await Promise.allSettled(unread.map(n => markAsRead(n.id)))
  }

  function getMemberNotifications(memberId) {
    return notifications.value.filter(n => n.memberId === memberId)
  }

  function getUnreadCount(memberId) {
    return notifications.value.filter(n => n.memberId === memberId && !n.readStatus).length
  }

  async function sendManualReminder(memberId, bookId, memberName, bookTitle) {
    try {
      await apiFetch('/services/reminders/send', {
        method: 'POST',
        body: JSON.stringify({ memberId, bookId, memberName, bookTitle })
      })
      
      // Optimistically add a local entry to track the sent time
      notifications.value.unshift({
        id: Date.now(),
        memberId,
        bookId,
        type: 'due_soon',
        message: `Manual reminder sent for ${bookTitle}`,
        sentAt: new Date().toISOString(),
        readStatus: false
      })
    } catch (e) {
      console.error('Failed to send reminder', e)
    }
  }

  function getLastReminderTime(memberId, bookId) {
    const relevant = notifications.value.filter(n => 
      n.memberId === memberId && 
      n.bookId === bookId && 
      (n.type === 'due_soon' || n.message?.toLowerCase().includes('reminder'))
    )
    if (relevant.length === 0) return null
    
    const latest = relevant.reduce((latest, current) => {
      return new Date(current.sentAt) > new Date(latest.sentAt) ? current : latest
    })
    return latest.sentAt
  }

  return {
    notifications,
    fetchMemberNotifications,
    markAsRead,
    markAllAsRead,
    getMemberNotifications,
    getUnreadCount,
    sendManualReminder,
    getLastReminderTime,
  }
})
