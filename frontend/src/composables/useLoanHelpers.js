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

  // Get CSS badge class based on loan status
  function getLoanStatusBadgeClass(record) {
    if (isOverdue(record)) return 'badge-danger'
    if (isDueSoon(record)) return 'badge-warning'
    return 'badge-info'
  }

  // Get display label for loan status
  function getLoanStatusLabel(record) {
    if (isOverdue(record)) return 'Overdue'
    if (isDueSoon(record)) return 'Due Soon'
    return 'Active'
  }

  return {
    isOverdue,
    isDueSoon,
    getLoanStatusBadgeClass,
    getLoanStatusLabel,
  }
}
