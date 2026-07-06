<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Edit Book</h2>
    </div>
    <div v-if="!book" class="card">
      <div class="empty-state">
        <p class="empty-state-text">Book not found</p>
        <router-link to="/admin/catalogue" class="btn btn-primary btn-sm">Back to Catalogue</router-link>
      </div>
    </div>
    <div v-else class="card form-card">
      <form @submit.prevent="handleUpdate" class="book-form">
        <div v-if="message" class="alert" :class="isError ? 'alert-danger' : 'alert-success'">{{ message }}</div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Title *</label>
            <input v-model="form.title" class="form-input" required />
          </div>
          <div class="form-group">
            <label class="form-label">Author *</label>
            <input v-model="form.author" class="form-input" required />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Unique Book Code *</label>
            <input v-model="form.uniqueCode" class="form-input" required />
          </div>
          <div class="form-group">
            <label class="form-label">Section Name *</label>
            <input v-model="form.section" class="form-input" required />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Shelf Number *</label>
            <input v-model="form.shelfNo" class="form-input" required />
          </div>
          <div class="form-group">
            <label class="form-label">Total Copies *</label>
            <input v-model.number="form.totalCopies" type="number" min="1" class="form-input" required />
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Available Copies *</label>
          <input v-model.number="form.availableCopies" type="number" min="0" :max="form.totalCopies" class="form-input" required />
        </div>
        <div class="form-group">
          <label class="form-label">Description</label>
          <textarea v-model="form.description" class="form-textarea"></textarea>
        </div>
        <div class="form-actions">
          <router-link to="/admin/catalogue" class="btn btn-outline">Cancel</router-link>
          <button type="submit" class="btn btn-primary btn-lg">Save Changes</button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useBookStore } from '../../stores/books'

const bookStore = useBookStore()
const route = useRoute()
const router = useRouter()
const book = ref(null)
const message = ref('')
const isError = ref(false)

const form = reactive({ title: '', author: '', uniqueCode: '', section: '', shelfNo: '', totalCopies: 1, availableCopies: 1, description: '', coverColor: '' })

onMounted(() => {
  book.value = bookStore.getBook(route.params.id)
  if (book.value) Object.assign(form, book.value)
})

function handleUpdate() {
  const existing = bookStore.getBookByCode(form.uniqueCode)
  if (existing && existing.id !== book.value.id) {
    message.value = 'Book code already exists!'
    isError.value = true
    return
  }
  bookStore.updateBook(book.value.id, { ...form })
  message.value = 'Book updated successfully!'
  isError.value = false
  setTimeout(() => router.push('/admin/catalogue'), 800)
}
</script>

<style scoped>
.form-card { max-width: 720px; padding: 32px; }
.book-form { display: flex; flex-direction: column; gap: 18px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.form-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 8px; }
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }
</style>
