import { defineStore } from 'pinia'
import { ref } from 'vue'
import { apiFetch } from '../composables/api'

export const useActivityLogStore = defineStore('activityLog', () => {
  const logs = ref([])

  // Fetch logs from backend
  async function fetchLogs() {
    try {
      const response = await apiFetch('/logs/?limit=1000')
      if (response.ok) {
        const result = await response.json()
        logs.value = result.data || []
      }
    } catch (e) {
      console.error("Failed to fetch logs", e)
    }
  }

  // Keep addLog for frontend-only events like 'reminder_sent'
  // Note: These will only stay in memory for the current session.
  function addLog(type, bookTitle, bookCode, memberName, memberCode, details = '') {
    const log = {
      id: Date.now() + Math.random(),
      type,
      bookTitle,
      bookCode,
      memberName,
      memberCode,
      timestamp: new Date().toISOString(),
      details,
    }
    logs.value.unshift(log)
  }

  function getFilteredLogs(search = '', typeFilter = '') {
    let result = [...logs.value]

    if (typeFilter) {
      // Handle the fact that backend might return different type casings, e.g. "ISSUE" vs "issued"
      result = result.filter(l => (l.type || '').toLowerCase() === typeFilter.toLowerCase())
    }

    if (search) {
      const q = search.toLowerCase()
      result = result.filter(l => {
        const bookTitle = l.bookTitle || ''
        const memberName = l.memberName || ''
        const bookCode = l.bookCode || ''
        const memberCode = l.memberCode || ''
        const details = l.details || ''

        return bookTitle.toLowerCase().includes(q) ||
          memberName.toLowerCase().includes(q) ||
          bookCode.toLowerCase().includes(q) ||
          memberCode.toLowerCase().includes(q) ||
          details.toLowerCase().includes(q)
      })
    }

    return result.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
  }

  return { logs, fetchLogs, addLog, getFilteredLogs }
})
