<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Book Catalogue</h2>
      <button class="btn btn-primary" @click="showAddModal = true">+ Add Book</button>
    </div>

    <div class="toolbar">
      <input v-model="search" type="text" class="form-input toolbar-search" placeholder="Search by title, author, code, section..." />
      <select v-model="sectionFilter" class="form-select toolbar-filter">
        <option value="">All Sections</option>
        <option v-for="s in bookStore.sections" :key="s" :value="s">{{ s }}</option>
      </select>
      <select v-model="statusFilter" class="form-select toolbar-filter">
        <option value="">All Status</option>
        <option value="Available">Available</option>
        <option value="Issued">Issued</option>
      </select>
    </div>

    <BookTable :books="filteredBooks" :read-only="false" :actions="tableActions" />

    <!-- Add Book Modal -->
    <Modal v-if="showAddModal" title="Add New Book" @close="showAddModal = false" :large="true">
      <form @submit.prevent="handleAddBook" class="modal-form">
        <div v-if="addMessage" class="alert" :class="addSuccess ? 'alert-success' : 'alert-danger'">{{ addMessage }}</div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Title *</label>
            <input v-model="addForm.title" class="form-input" required placeholder="Enter book title" />
          </div>
          <div class="form-group">
            <label class="form-label">Author *</label>
            <input v-model="addForm.author" class="form-input" required placeholder="Enter author name" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Unique Book Code *</label>
            <input v-model="addForm.uniqueCode" class="form-input" required placeholder="e.g. BK013" />
          </div>
          <div class="form-group">
            <label class="form-label">Section Name *</label>
            <input v-model="addForm.section" class="form-input" required placeholder="e.g. Fiction, Science" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Shelf Number *</label>
            <input v-model="addForm.shelfNo" class="form-input" required placeholder="e.g. A-1" />
          </div>
          <div class="form-group">
            <label class="form-label">Total Copies *</label>
            <input v-model.number="addForm.totalCopies" type="number" min="1" class="form-input" required />
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Description</label>
          <textarea v-model="addForm.description" class="form-textarea" placeholder="Brief description of the book"></textarea>
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-outline" @click="showAddModal = false">Cancel</button>
          <button type="submit" class="btn btn-primary">Save Book</button>
        </div>
      </form>
    </Modal>

    <!-- Delete Confirmation Modal -->
    <Modal v-if="showDeleteModal" title="Delete Book" @close="showDeleteModal = false">
      <ConfirmDialog
        :message="`Are you sure you want to delete '${bookToDelete?.title}'? This action cannot be undone.`"
        confirmText="Delete" type="danger"
        @confirm="deleteBook" @cancel="showDeleteModal = false"
      />
    </Modal>

    <!-- Warning Modal -->
    <Modal v-if="showWarningModal" title="Action Denied" @close="showWarningModal = false">
      <div class="alert alert-danger" style="margin-bottom: 16px;">
        {{ warningMessage }}
      </div>
      <div class="modal-actions">
        <button type="button" class="btn btn-outline" @click="showWarningModal = false">Close</button>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import { useRouter } from 'vue-router'
import Modal from '../../components/common/Modal.vue'
import ConfirmDialog from '../../components/common/ConfirmDialog.vue'
import BookTable from '../../components/common/BookTable.vue'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'

const router = useRouter()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const search = ref('')
const sectionFilter = ref('')
const statusFilter = ref('')
const showDeleteModal = ref(false)
const bookToDelete = ref(null)
const showAddModal = ref(false)
const addMessage = ref('')
const addSuccess = ref(false)
const showWarningModal = ref(false)
const warningMessage = ref('')

const colors = ['#3b82f6', '#10b981', '#8b5cf6', '#f59e0b', '#ef4444', '#06b6d4', '#84cc16', '#ec4899', '#7c3aed', '#ea580c']

const addForm = reactive({
  title: '', author: '', uniqueCode: '', section: '', shelfNo: '',
  totalCopies: 1, description: '', coverColor: colors[Math.floor(Math.random() * colors.length)],
})

const tableActions = computed(() => [
  { id: 'edit', icon: '✏️', title: 'Edit', handler: (book) => router.push(`/admin/books/edit/${book.id}`) },
  { id: 'delete', icon: '🗑️', title: 'Delete', handler: (book) => confirmDelete(book) },
])

const filteredBooks = computed(() => {
  const q = search.value.toLowerCase()
  return bookStore.books.filter(b => {
    const matchSearch = !q ||
      b.title.toLowerCase().includes(q) ||
      b.author.toLowerCase().includes(q) ||
      b.section.toLowerCase().includes(q) ||
      b.uniqueCode.toLowerCase().includes(q) ||
      b.shelfNo.toLowerCase().includes(q)
    const matchSection = !sectionFilter.value || b.section === sectionFilter.value
    const status = bookStore.getBookStatus(b)
    const matchStatus = !statusFilter.value || status === statusFilter.value
    return matchSearch && matchSection && matchStatus
  })
})

function handleAddBook() {
  addMessage.value = ''
  if (bookStore.getBookByCode(addForm.uniqueCode)) {
    addMessage.value = 'A book with this code already exists!'
    addSuccess.value = false
    return
  }
  bookStore.addBook({ ...addForm, availableCopies: addForm.totalCopies })
  addMessage.value = 'Book added successfully!'
  addSuccess.value = true
  setTimeout(() => {
    showAddModal.value = false
    addMessage.value = ''
    Object.assign(addForm, { title: '', author: '', uniqueCode: '', section: '', shelfNo: '', totalCopies: 1, description: '', coverColor: colors[Math.floor(Math.random() * colors.length)] })
  }, 600)
}

function confirmDelete(book) {
  const activeLoans = borrowStore.getAllActiveRecords().filter(r => r.bookId === book.id)
  if (activeLoans.length > 0) {
    warningMessage.value = `Cannot delete '${book.title}'. There are currently ${activeLoans.length} active loan(s) for this book.`
    showWarningModal.value = true
    return
  }
  bookToDelete.value = book
  showDeleteModal.value = true
}
function deleteBook() { bookStore.deleteBook(bookToDelete.value.id); showDeleteModal.value = false }
</script>

<style scoped>
.toolbar { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; }
.toolbar-search { flex: 1; min-width: 280px; }
.toolbar-filter { width: 160px; }
.modal-form { display: flex; flex-direction: column; gap: 14px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 8px; }
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }
</style>
