import { defineStore } from 'pinia'
import { ref } from 'vue'

const STORAGE_KEY = 'libraryActivityLog'

export const useActivityLogStore = defineStore('activityLog', () => {
  const logs = ref(JSON.parse(localStorage.getItem(STORAGE_KEY)) || [
    { id: 1, type: 'issued', bookTitle: 'The Great Gatsby', bookCode: 'BK001', memberName: 'Rahul Sharma', memberCode: 'MEM001', timestamp: '2026-06-15T10:30:00', details: 'Due: 2026-07-01' },
    { id: 2, type: 'issued', bookTitle: 'A Brief History of Time', bookCode: 'BK003', memberName: 'Priya Patel', memberCode: 'MEM002', timestamp: '2026-06-20T11:00:00', details: 'Due: 2026-07-05' },
    { id: 3, type: 'returned', bookTitle: 'Clean Code', bookCode: 'BK006', memberName: 'Rahul Sharma', memberCode: 'MEM001', timestamp: '2026-05-23T14:20:00', details: 'Fine: Rs.0' },
    { id: 4, type: 'issued', bookTitle: '1984', bookCode: 'BK010', memberName: 'Amit Kumar', memberCode: 'MEM003', timestamp: '2026-06-25T09:15:00', details: 'Due: 2026-07-10' },
    { id: 5, type: 'issued', bookTitle: 'The Da Vinci Code', bookCode: 'BK011', memberName: 'Sneha Reddy', memberCode: 'MEM004', timestamp: '2026-06-01T16:00:00', details: 'Due: 2026-06-15' },
    { id: 6, type: 'returned', bookTitle: 'Atomic Habits', bookCode: 'BK007', memberName: 'Priya Patel', memberCode: 'MEM002', timestamp: '2026-06-01T13:45:00', details: 'Fine: Rs.0' },
    { id: 7, type: 'issued', bookTitle: 'Wings of Fire', bookCode: 'BK012', memberName: 'Rahul Sharma', memberCode: 'MEM001', timestamp: '2026-06-28T10:00:00', details: 'Due: 2026-07-12' },
    { id: 8, type: 'renewed', bookTitle: '1984', bookCode: 'BK010', memberName: 'Amit Kumar', memberCode: 'MEM003', timestamp: '2026-07-01T12:00:00', details: 'Extended to 2026-07-24' },
    { id: 9, type: 'reminder_sent', bookTitle: 'The Da Vinci Code', bookCode: 'BK011', memberName: 'Sneha Reddy', memberCode: 'MEM004', timestamp: '2026-07-03T09:00:00', details: 'Reminder sent' },
    { id: 10, type: 'returned', bookTitle: 'The Great Gatsby', bookCode: 'BK001', memberName: 'Rahul Sharma', memberCode: 'MEM001', timestamp: '2026-05-23T14:20:00', details: 'Fine: Rs.0' },
  ])

  function persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(logs.value))
  }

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
    persist()
  }

  function getFilteredLogs(search = '', typeFilter = '') {
    let result = [...logs.value]

    if (typeFilter) {
      result = result.filter(l => l.type === typeFilter)
    }

    if (search) {
      const q = search.toLowerCase()
      result = result.filter(l =>
        l.bookTitle.toLowerCase().includes(q) ||
        l.memberName.toLowerCase().includes(q) ||
        l.bookCode.toLowerCase().includes(q) ||
        l.memberCode.toLowerCase().includes(q) ||
        l.details.toLowerCase().includes(q)
      )
    }

    return result.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
  }

  return { logs, addLog, getFilteredLogs, persist }
})
