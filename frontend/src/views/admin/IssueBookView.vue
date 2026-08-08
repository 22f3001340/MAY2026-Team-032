<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Issue Book</h2>
    </div>
    <div class="card issue-card">
      <form @submit.prevent="handleIssue" class="issue-form">
        <div v-if="message" class="alert" :class="success ? 'alert-success' : 'alert-danger'">{{ message }}</div>

        <div class="form-group">
          <label class="form-label">Member Code or Name *</label>
          <input v-model="memberSearch" type="text" class="form-input" placeholder="Type member code or name..." />
        </div>
        <div v-if="memberSearch && filteredMembers.length > 0" class="search-results">
          <div v-for="m in filteredMembers" :key="m.id" class="search-result-item" :class="{ selected: form.memberId === m.id }" @click="selectMember(m)">
            <div class="member-avatar-sm">{{ m.name[0] }}</div>
            <div><span class="result-title">{{ m.name }}</span><span class="result-meta">{{ m.memberCode }} · {{ m.email }}</span></div>
          </div>
        </div>
        <div v-if="form.memberId" class="selected-chip">
          <span>{{ selectedMember?.name }} ({{ selectedMember?.memberCode }})</span>
          <button type="button" class="chip-remove" @click="form.memberId = null">✕</button>
        </div>

        <div class="form-group">
          <label class="form-label">Search Book *</label>
          <input v-model="bookSearch" type="text" class="form-input" placeholder="Type to search books by title, code..." />
        </div>
        <div v-if="bookSearch && filteredBooks.length > 0" class="search-results">
          <div v-for="book in filteredBooks" :key="book.id" class="search-result-item" :class="{ selected: form.bookId === book.id }" @click="selectBook(book)">
            <div class="book-thumb-sm" :style="{ background: book.coverColor }">{{ book.title[0] }}</div>
            <div><span class="result-title">{{ book.title }}</span><span class="result-meta">{{ book.uniqueCode }} · {{ book.section }} · Shelf {{ book.shelfNo }}</span></div>
            <span :class="book.availableCopies > 0 ? 'badge badge-success' : 'badge badge-danger'">{{ book.availableCopies }} avail</span>
          </div>
        </div>
        <div v-if="form.bookId" class="selected-chip">
          <span>{{ selectedBook?.title }} ({{ selectedBook?.uniqueCode }})</span>
          <button type="button" class="chip-remove" @click="form.bookId = null">✕</button>
        </div>

        <div class="info-box" v-if="form.bookId && form.memberId">
          <p>📅 Loan period: <strong>{{ borrowStore.LOAN_PERIOD_DAYS }} days</strong></p>
          <p>📆 Due date: <strong>{{ computedDueDate }}</strong></p>
        </div>

        <button type="submit" class="btn btn-primary btn-lg" :disabled="!form.memberId || !form.bookId || isSubmitting">
          {{ isSubmitting ? '📤 Issuing...' : '📤 Issue Book' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const { getBook: getLookupBook } = useLookupHelpers()

const form = reactive({ memberId: null, bookId: null })
const memberSearch = ref('')
const bookSearch = ref('')
const message = ref('')
const success = ref(false)
const isSubmitting = ref(false)

const filteredMembers = computed(() => {
  const q = memberSearch.value.toLowerCase()
  return auth.allMembers.filter(m => m.name.toLowerCase().includes(q) || m.memberCode.toLowerCase().includes(q))
})
const filteredBooks = computed(() => {
  if (!bookSearch.value) return []
  return bookStore.searchBooks(bookSearch.value).filter(b => b.availableCopies > 0)
})
const selectedMember = computed(() => auth.getMember(form.memberId))
const selectedBook = computed(() => bookStore.getBook(form.bookId))
const computedDueDate = computed(() => {
  const d = new Date(); d.setDate(d.getDate() + borrowStore.LOAN_PERIOD_DAYS)
  return d.toISOString().split('T')[0]
})

function selectMember(m) { form.memberId = m.id; memberSearch.value = m.name }
function selectBook(b) { form.bookId = b.id; bookSearch.value = b.title }

async function handleIssue() {
  if (isSubmitting.value) return
  isSubmitting.value = true
  message.value = ''
  try {
    const result = await borrowStore.issueBook(form.memberId, form.bookId)
    if (result.success) {
      message.value = `Book issued! Due: ${new Date(result.record.dueDate).toLocaleDateString()}`
      success.value = true
      form.memberId = null; form.bookId = null; memberSearch.value = ''; bookSearch.value = ''
    } else {
      message.value = result.message || 'Failed to issue book'; success.value = false
    }
  } catch (e) {
    message.value = 'An error occurred while issuing the book.'; success.value = false
  } finally {
    isSubmitting.value = false
  }
}
</script>

<style scoped>
.issue-card { max-width: 640px; }
.issue-form { display: flex; flex-direction: column; gap: 16px; padding: 24px; }
.search-results {
  border: 1px solid var(--border); border-radius: var(--radius);
  max-height: 200px; overflow-y: auto;
}
.search-result-item {
  display: flex; align-items: center; gap: 10px; padding: 10px 14px;
  cursor: pointer; transition: background var(--transition); border-bottom: 1px solid var(--border-light);
}
.search-result-item:last-child { border-bottom: none; }
.search-result-item:hover { background: var(--bg); }
.search-result-item.selected { background: var(--primary-light); }
.member-avatar-sm {
  width: 32px; height: 32px; border-radius: 50%; background: var(--primary);
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.75rem; flex-shrink: 0;
}
.book-thumb-sm {
  width: 32px; height: 42px; border-radius: 3px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 0.75rem; flex-shrink: 0;
}
.result-title { display: block; font-weight: 500; font-size: 0.88rem; }
.result-meta { display: block; font-size: 0.75rem; color: var(--text-light); }
.selected-chip {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 12px; background: var(--primary-light); color: var(--primary);
  border-radius: 20px; font-size: 0.85rem; font-weight: 500;
}
.chip-remove { background: none; color: var(--primary); font-weight: 700; }
.info-box {
  background: var(--info-light); padding: 12px 16px; border-radius: var(--radius);
  font-size: 0.85rem; display: flex; flex-direction: column; gap: 4px;
}
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }
</style>
