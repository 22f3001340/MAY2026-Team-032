import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiFetch } from '../composables/api'

export const useAuthStore = defineStore('auth', () => {
  const currentUser = ref(JSON.parse(localStorage.getItem('currentUser')) || null)
  const users = ref([])

  const isLoggedIn = computed(() => !!currentUser.value)
  const isAdmin = computed(() => currentUser.value?.role === 'admin')
  const allMembers = computed(() => users.value.filter(u => u.role === 'member'))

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
      }
    } catch (e) {
      console.error("Failed to update profile", e)
    }
  }

  async function logout() {
    try {
      await apiFetch('/auth/logout', { method: 'POST' })
    } catch (e) {
      console.error("Failed to logout on server", e)
    } finally {
      currentUser.value = null
      localStorage.removeItem('currentUser')
    }
  }

  async function fetchUsers() {
    try {
      const response = await apiFetch('/auth/users')
      if (response.ok) {
        users.value = await response.json()
      }
    } catch (e) {
      console.error("Failed to fetch users", e)
    }
  }

  function getMember(id) {
    return users.value.find(u => u.id === id)
  }

  function getMemberByCode(code) {
    return users.value.find(u => u.memberCode === code && u.role === 'member')
  }

  return { currentUser, users, isLoggedIn, isAdmin, allMembers, login, register, registerMember, updateProfile, logout, getMember, getMemberByCode, fetchUsers }
})
