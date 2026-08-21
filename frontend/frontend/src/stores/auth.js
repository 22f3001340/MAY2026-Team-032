import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiFetch } from '../composables/api'

export const useAuthStore = defineStore('auth', () => {
  const currentUser = ref(JSON.parse(localStorage.getItem('currentUser')) || null)
  const users = ref([])
  const sessionPassword = ref('')

  const isLoggedIn = computed(() => !!currentUser.value)
  const isAdmin = computed(() => currentUser.value?.role === 'admin')
  const allMembers = computed(() => users.value.filter(u => u.role === 'member' && u.is_active !== false))

  // ── Item #13: Refresh user session on load ─────────────────────────────────
  async function refreshCurrentUser() {
    try {
      const response = await apiFetch('/auth/me')
      if (response.ok) {
        const user = await response.json()
        currentUser.value = { ...user }
        localStorage.setItem('currentUser', JSON.stringify(user))
      } else {
        // Session expired — clear stale data
        currentUser.value = null
        localStorage.removeItem('currentUser')
      }
    } catch (e) {
      console.error('Failed to refresh user session', e)
    }
  }

  async function login(email, password) {
    try {
      const response = await apiFetch('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password })
      })
      if (response.ok) {
        const user = await response.json()
        currentUser.value = { ...user }
        localStorage.setItem('currentUser', JSON.stringify(user))
        sessionPassword.value = password
        return { success: true, user }
      } else {
        const error = await response.json()
        return { success: false, message: error.detail || 'Invalid email or password' }
      }
    } catch (e) {
      return { success: false, message: 'Network error occurred' }
    }
  }

  async function register(data) {
    try {
      const response = await apiFetch('/auth/register', {
        method: 'POST',
        body: JSON.stringify(data)
      })
      if (response.ok) {
        const user = await response.json()
        return { success: true, user }
      } else {
        const error = await response.json()
        return { success: false, message: error.detail || 'Registration failed' }
      }
    } catch (e) {
      return { success: false, message: 'Network error occurred' }
    }
  }

  async function registerMember(data) {
    const res = await register(data)
    if (res.success) {
      await fetchUsers()
      return { success: true, member: res.user }
    }
    return res
  }

  async function updateProfile(data) {
    try {
      const response = await apiFetch('/auth/me', {
        method: 'PATCH',
        body: JSON.stringify(data)
      })
      if (response.ok) {
        const updatedUser = await response.json()
        currentUser.value = { ...updatedUser }
        localStorage.setItem('currentUser', JSON.stringify(updatedUser))
        return { success: true }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to update profile' }
      }
    } catch (e) {
      console.error('Failed to update profile', e)
      return { success: false, message: 'Network error' }
    }
  }

  // ── Item #5: Change Password ───────────────────────────────────────────────
  async function changePassword(currentPassword, newPassword) {
    try {
      const response = await apiFetch('/auth/password', {
        method: 'PUT',
        body: JSON.stringify({ current_password: currentPassword || sessionPassword.value, new_password: newPassword })
      })
      if (response.ok) {
        sessionPassword.value = newPassword
        return { success: true }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to change password' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  async function logout() {
    try {
      await apiFetch('/auth/logout', { method: 'POST' })
    } catch (e) {
      console.error('Failed to logout on server', e)
    } finally {
      currentUser.value = null
      localStorage.removeItem('currentUser')
      sessionPassword.value = ''
    }
  }

  async function fetchUsers() {
    try {
      const response = await apiFetch('/auth/users')
      if (response.ok) {
        users.value = await response.json()
      }
    } catch (e) {
      console.error('Failed to fetch users', e)
    }
  }

  function getMember(id) {
    return users.value.find(u => u.id === id)
  }

  async function deleteMember(id) {
    try {
      const response = await apiFetch(`/auth/users/${id}`, { method: 'DELETE' })
      if (response.ok) {
        const member = users.value.find(u => u.id === id)
        if (member) member.is_active = false
        return { success: true }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to delete member' }
      }
    } catch (e) {
      return { success: false, message: 'Network error occurred' }
    }
  }

  function getMemberByCode(code) {
    return users.value.find(u => u.memberCode === code && u.role === 'member')
  }

  return {
    currentUser, users, isLoggedIn, isAdmin, allMembers,
    login, register, registerMember, updateProfile, changePassword,
    logout, getMember, getMemberByCode, fetchUsers, refreshCurrentUser, deleteMember
  }
})
