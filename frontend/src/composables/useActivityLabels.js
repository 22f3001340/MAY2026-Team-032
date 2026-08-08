// Composable for shared activity log label and badge helpers
export function useActivityLabels() {
  // Get CSS badge class based on activity type
  function getActivityBadgeClass(type) {
    const map = {
      issued: 'badge-info',
      returned: 'badge-success',
      renewed: 'badge-primary',
      reminder_sent: 'badge-warning',
    }
    return map[type] || 'badge-info'
  }

  // Get display label for activity type
  function getActivityLabel(type) {
    const map = {
      issued: 'Issued',
      returned: 'Returned',
      renewed: 'Renewed',
      reminder_sent: 'Reminder Sent',
    }
    return map[type] || type
  }

  // Get CSS class for details text based on content
  function getDetailsClass(log) {
    if (log.details.includes('Fine: Rs.0') || log.details.includes('Fine: Rs.0')) return ''
    if (log.details.includes('Fine:')) return 'text-danger'
    if (log.type === 'renewed') return 'text-primary'
    return ''
  }

  return {
    getActivityBadgeClass,
    getActivityLabel,
    getDetailsClass,
  }
}
