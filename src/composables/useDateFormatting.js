// Composable for shared date formatting utilities
export function useDateFormatting() {
  // Format timestamp to date string
  function formatDate(timestamp) {
    const d = new Date(timestamp)
    return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })
  }

  // Format timestamp to time string
  function formatTime(timestamp) {
    const d = new Date(timestamp)
    return d.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })
  }

  // Format timestamp to date and time string
  function formatDateTime(timestamp) {
    return `${formatDate(timestamp)} ${formatTime(timestamp)}`
  }

  return {
    formatDate,
    formatTime,
    formatDateTime,
  }
}
