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

    <!-- Edit Book Modal -->
    <Modal v-if="showEditModal" title="Edit Book" @close="closeEdit" :large="true">
      <form @submit.prevent="handleUpdateBook" class="modal-form">
        <div v-if="editMessage" class="alert" :class="editSuccess ? 'alert-success' : 'alert-danger'">{{ editMessage }}</div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Title *</label>
            <input v-model="editForm.title" class="form-input" required placeholder="Enter book title" />
          </div>
          <div class="form-group">
            <label class="form-label">Author *</label>
            <input v-model="editForm.author" class="form-input" required placeholder="Enter author name" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Unique Book Code *</label>
            <input v-model="editForm.uniqueCode" class="form-input" required placeholder="e.g. BK013" />
          </div>
          <div class="form-group">
            <label class="form-label">Section Name *</label>
            <input v-model="editForm.section" class="form-input" required placeholder="e.g. Fiction, Science" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Shelf Number *</label>
            <input v-model="editForm.shelfNo" class="form-input" required placeholder="e.g. A-1" />
          </div>
          <div class="form-group">
            <label class="form-label">Total Copies *</label>
            <input v-model.number="editForm.totalCopies" type="number" min="1" class="form-input" required />
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Description</label>
          <textarea v-model="editForm.description" class="form-textarea" placeholder="Brief description of the book"></textarea>
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-outline" @click="closeEdit">Cancel</button>
          <button type="submit" class="btn btn-primary">Save Changes</button>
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
    <Modal v-if="showWarningModal" title="Cannot Delete Book" @close="showWarningModal = false">
      <div class="warn-body">
        <div class="warn-icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" /><line x1="12" y1="9" x2="12" y2="13" /><line x1="12" y1="17" x2="12.01" y2="17" /></svg>
        </div>
        <div class="warn-text">
          <p class="warn-book">"{{ warnedBook?.title }}"</p>
          <p class="warn-msg">
            This book has <strong class="warn-count">{{ warnedLoans }}</strong> active loan{{ warnedLoans !== 1 ? 's' : '' }}.
            Return the book first, then you can delete it.
          </p>
        </div>
      </div>
      <div class="modal-actions">
        <button type="button" class="btn btn-primary" @click="showWarningModal = false">Got it</button>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import Modal from '../../components/common/Modal.vue'
import ConfirmDialog from '../../components/common/ConfirmDialog.vue'
import BookTable from '../../components/common/BookTable.vue'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'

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
const showEditModal = ref(false)
const editingBookId = ref(null)
const editMessage = ref('')
const editSuccess = ref(false)
const showWarningModal = ref(false)
const warnedBook = ref(null)
const warnedLoans = ref(0)

const colors = ['#3b82f6', '#10b981', '#8b5cf6', '#f59e0b', '#ef4444', '#06b6d4', '#84cc16', '#ec4899', '#7c3aed', '#ea580c']

const addForm = reactive({
  title: '', author: '', uniqueCode: '', section: '', shelfNo: '',
  totalCopies: 1, description: '', coverColor: colors[Math.floor(Math.random() * colors.length)],
})

const editForm = reactive({
  title: '', author: '', uniqueCode: '', section: '', shelfNo: '',
  totalCopies: 1, description: '', coverColor: '',
})

const tableActions = computed(() => [
  { id: 'edit', icon: '✏️', title: 'Edit', handler: (book) => openEdit(book) },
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

function openEdit(book) {
  editingBookId.value = book.id
  Object.assign(editForm, {
    title: book.title,
    author: book.author,
    uniqueCode: book.uniqueCode,
    section: book.section,
    shelfNo: book.shelfNo,
    totalCopies: book.totalCopies,
    description: book.description || '',
    coverColor: book.coverColor || colors[Math.floor(Math.random() * colors.length)],
  })
  editMessage.value = ''
  editSuccess.value = false
  showEditModal.value = true
}

function closeEdit() {
  showEditModal.value = false
  editMessage.value = ''
  editingBookId.value = null
}

function handleUpdateBook() {
  editMessage.value = ''
  const existing = bookStore.getBookByCode(editForm.uniqueCode)
  if (existing && existing.id !== editingBookId.value) {
    editMessage.value = 'A book with this code already exists!'
    editSuccess.value = false
    return
  }
  bookStore.updateBook(editingBookId.value, { ...editForm })
  editMessage.value = 'Book updated successfully!'
  editSuccess.value = true
  setTimeout(() => { closeEdit() }, 800)
}

function confirmDelete(book) {
  const activeLoans = borrowStore.getAllActiveRecords().filter(r => r.bookId === book.id)
  if (activeLoans.length > 0) {
    warnedBook.value = book
    warnedLoans.value = activeLoans.length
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

.warn-body { display: flex; gap: 16px; align-items: flex-start; }
.warn-icon {
  width: 52px; height: 52px; border-radius: 14px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  background: var(--danger-light); color: var(--danger);
}
.warn-text { flex: 1; min-width: 0; }
.warn-book { font-size: 1rem; font-weight: 700; color: var(--text); margin-bottom: 6px; }
.warn-msg { font-size: 0.88rem; color: var(--text-secondary); line-height: 1.55; }
.warn-count { color: var(--danger); }
</style>
