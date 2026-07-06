import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const currentUser = ref(JSON.parse(localStorage.getItem('currentUser')) || null)
  const users = ref(JSON.parse(localStorage.getItem('libraryUsers')) || [
    { id: 1, name: 'Admin User', email: 'admin@library.com', password: 'admin123', role: 'admin', contact: '9999999999', joinDate: '2024-01-01', memberCode: 'ADM001' },
    { id: 2, name: 'Rahul Sharma', email: 'rahul@email.com', password: 'user123', role: 'member', contact: '8888888888', joinDate: '2024-03-15', memberCode: 'MEM001' },
    { id: 3, name: 'Priya Patel', email: 'priya@email.com', password: 'user123', role: 'member', contact: '7777777777', joinDate: '2024-06-20', memberCode: 'MEM002' },
    { id: 4, name: 'Amit Kumar', email: 'amit@email.com', password: 'user123', role: 'member', contact: '6666666666', joinDate: '2025-01-10', memberCode: 'MEM003' },
    { id: 5, name: 'Sneha Reddy', email: 'sneha@email.com', password: 'user123', role: 'member', contact: '5555555555', joinDate: '2025-04-05', memberCode: 'MEM004' },
  ])

  const isLoggedIn = computed(() => !!currentUser.value)
  const isAdmin = computed(() => currentUser.value?.role === 'admin')
  const allMembers = computed(() => users.value.filter(u => u.role === 'member'))

  function persist() {
    localStorage.setItem('libraryUsers', JSON.stringify(users.value))
  }

  function login(email, password) {
    const user = users.value.find(u => u.email === email && u.password === password)
    if (user) {
      currentUser.value = { ...user }
      localStorage.setItem('currentUser', JSON.stringify(user))
      return { success: true, user }
    }
    return { success: false, message: 'Invalid email or password' }
  }

  function register(data) {
    if (users.value.find(u => u.email === data.email)) {
      return { success: false, message: 'Email already registered' }
    }
    const memberCount = users.value.filter(u => u.role === 'member').length
    const newUser = {
      id: Date.now(),
      name: data.name,
      email: data.email,
      password: data.password,
      role: 'member',
      contact: data.contact || '',
      joinDate: new Date().toISOString().split('T')[0],
      memberCode: 'MEM' + String(memberCount + 1).padStart(3, '0'),
    }
    users.value.push(newUser)
    persist()
    return { success: true }
  }

  function registerMember(data) {
    const memberCount = users.value.filter(u => u.role === 'member').length
    const newUser = {
      id: Date.now(),
      name: data.name,
      email: data.email,
      password: data.password || 'member123',
      role: 'member',
      contact: data.contact || '',
      joinDate: new Date().toISOString().split('T')[0],
      memberCode: 'MEM' + String(memberCount + 1).padStart(3, '0'),
    }
    users.value.push(newUser)
    persist()
    return newUser
  }

  function updateProfile(data) {
    const idx = users.value.findIndex(u => u.id === currentUser.value.id)
    if (idx !== -1) {
      users.value[idx] = { ...users.value[idx], ...data }
      currentUser.value = { ...users.value[idx] }
      localStorage.setItem('currentUser', JSON.stringify(users.value[idx]))
      persist()
    }
  }

  function logout() {
    currentUser.value = null
    localStorage.removeItem('currentUser')
  }

  function getMember(id) {
    return users.value.find(u => u.id === id)
  }

  function getMemberByCode(code) {
    return users.value.find(u => u.memberCode === code && u.role === 'member')
  }

  return { currentUser, users, isLoggedIn, isAdmin, allMembers, login, register, registerMember, updateProfile, logout, getMember, getMemberByCode, persist }
})
