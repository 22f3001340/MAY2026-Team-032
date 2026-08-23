import { defineStore } from 'pinia'
import { ref } from 'vue'
import { apiFetch } from '../composables/api'

export const useActivityLogStore = defineStore('activityLog', () => {
  const logs = ref([])

  // Fetch logs from backend with pagination support (Item #9)
  async function fetchLogs(skip = 0, limit = 100) {
    try {
      const response = await apiFetch(`/logs/?skip=${skip}&limit=${limit}`)
      if (response.ok) {
        const result = await response.json()
        logs.value = result.data || []
        return { total: result.total_count, page: result.page }
      }
    } catch (e) {
      console.error('Failed to fetch logs', e)
    }
    return { total: 0 }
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

  return { logs, fetchLogs, getFilteredLogs }
})
