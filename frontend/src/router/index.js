import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', name: 'Home', component: () => import('../views/HomeView.vue'), meta: { public: true } },
  { path: '/login', name: 'Login', component: () => import('../views/auth/LoginView.vue'), meta: { guest: true } },
  { path: '/register', name: 'Register', component: () => import('../views/auth/RegisterView.vue'), meta: { guest: true } },
  {
    path: '/admin',
    component: () => import('../layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      { path: '', name: 'AdminDashboard', component: () => import('../views/admin/AdminDashboardView.vue') },
      { path: 'catalogue', name: 'BookCatalogue', component: () => import('../views/admin/BookCatalogueView.vue') },
      { path: 'books/edit/:id', name: 'EditBook', component: () => import('../views/admin/EditBookView.vue') },
      { path: 'members', name: 'MemberDirectory', component: () => import('../views/admin/MemberDirectoryView.vue') },
      { path: 'issue', name: 'IssueBook', component: () => import('../views/admin/IssueBookView.vue') },
      { path: 'returns', name: 'ReturnBook', component: () => import('../views/admin/ReturnBookView.vue') },
      { path: 'renewals', name: 'RenewalManagement', component: () => import('../views/admin/RenewalManagementView.vue') },
      { path: 'reminders', name: 'Reminders', component: () => import('../views/admin/RemindersView.vue') },
      { path: 'history', name: 'ActivityHistory', component: () => import('../views/admin/HistoryView.vue') },
    ],
  },
  {
    path: '/user',
    component: () => import('../layouts/UserLayout.vue'),
    meta: { requiresAuth: true, role: 'member' },
    children: [
      { path: '', name: 'MemberDashboard', component: () => import('../views/user/MemberDashboardView.vue') },
      { path: 'catalogue', name: 'BookAvailability', component: () => import('../views/user/BookAvailabilityView.vue') },
      { path: 'active', name: 'ActiveBorrowings', component: () => import('../views/user/ActiveBorrowingsView.vue') },
      { path: 'history', name: 'BorrowHistory', component: () => import('../views/user/BorrowHistoryView.vue') },
      { path: 'renew', name: 'RenewBook', component: () => import('../views/user/RenewBookView.vue') },
      { path: 'notifications', name: 'Notifications', component: () => import('../views/user/NotificationsView.vue') },
      { path: 'recommendations', name: 'Recommendations', component: () => import('../views/user/RecommendationsView.vue') },
      { path: 'profile', name: 'Profile', component: () => import('../views/user/ProfileView.vue') },
      { path: 'chat', name: 'LibraryChat', component: () => import('../views/user/ChatView.vue') },
    ],
  },
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: () => import('../views/NotFoundView.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const auth = useAuthStore()

  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    next({ name: 'Login' })
  } else if (to.meta.guest && auth.isLoggedIn) {
    next({ name: auth.isAdmin ? 'AdminDashboard' : 'MemberDashboard' })
  } else if (to.meta.role && auth.currentUser?.role !== to.meta.role) {
    next({ name: auth.isAdmin ? 'AdminDashboard' : 'MemberDashboard' })
  } else if (to.name === 'Home' && auth.isLoggedIn) {
    next({ name: auth.isAdmin ? 'AdminDashboard' : 'MemberDashboard' })
  } else {
    next()
  }
})

export default router
