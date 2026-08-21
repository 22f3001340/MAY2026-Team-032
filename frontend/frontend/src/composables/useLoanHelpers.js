// Composable for shared loan-related helpers used across admin and user views
export function useLoanHelpers() {
  // Check if a loan record is overdue
  function isOverdue(record) {
    const today = new Date().toISOString().split('T')[0]
    return record.status === 'overdue' || record.dueDate < today
  }

  // Check if a loan is due soon (within 3 days)
  function isDueSoon(record) {
    if (record.status !== 'active') return false
    const now = new Date()
    const due = new Date(record.dueDate)
    const daysUntilDue = (due - now) / (1000 * 60 * 60 * 24)
    return daysUntilDue <= 3 && daysUntilDue >= 0
  }

  return {
    isOverdue,
    isDueSoon,
  }
}
