export const API_BASE_URL = 'http://localhost:8000/api'

/**
 * A wrapper around fetch that automatically includes credentials (cookies)
 * and attaches the CSRF token for state-changing requests.
 * @param {string} endpoint - The API endpoint starting with a slash (e.g., '/auth/login').
 * @param {RequestInit} options - Standard fetch options.
 * @returns {Promise<Response>}
 */
export async function apiFetch(endpoint, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers,
  }

  // Extract CSRF token from cookies
  const getCookie = (name) => {
    const value = `; ${document.cookie}`
    const parts = value.split(`; ${name}=`)
    if (parts.length === 2) return parts.pop().split(';').shift()
    return null
  }
  
  const csrfToken = getCookie('csrf_token')
  if (csrfToken && ['POST', 'PUT', 'DELETE', 'PATCH'].includes((options.method || 'GET').toUpperCase())) {
    headers['X-CSRF-Token'] = csrfToken
  }

  const url = `${API_BASE_URL}${endpoint}`

  const response = await fetch(url, {
    ...options,
    headers,
    credentials: 'include' // Important for sending the httponly session_token cookie!
  })

  // Handle unauthorized responses globally
  if (response.status === 401) {
    localStorage.removeItem('currentUser')
  }

  return response
}
