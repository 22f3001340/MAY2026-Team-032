<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Borrow History</h2>
    </div>
    <div class="card">
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Book Code</th>
              <th>Book</th>
              <th>Section</th>
              <th>Issue Date</th>
              <th>Due Date</th>
              <th>Return Date</th>
              <th>Renewals</th>
              <th>Fine</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="record in records" :key="record.id">
              <td><code class="book-code">{{ getBook(record.bookId)?.uniqueCode }}</code></td>
              <td class="font-medium">{{ getBookTitle(record.bookId) }}</td>
              <td>{{ getBook(record.bookId)?.section }}</td>
              <td>{{ formatDate(record.issueDate) }}</td>
              <td>{{ formatDate(record.dueDate) }}</td>
              <td>{{ formatDate(record.returnDate) }}</td>
              <td>{{ record.renewals }}</td>
              <td>
                <span v-if="record.fineAmount > 0" class="text-danger">Rs.{{ record.fineAmount }}</span>
                <span v-else class="text-secondary">—</span>
              </td>
              <td>
                <span v-if="record.status === 'returned'" class="badge badge-success">Returned</span>
                <span v-else-if="record.status === 'overdue'" class="badge badge-danger">Overdue</span>
                <span v-else class="badge badge-info">Active</span>
              </td>
            </tr>
            <tr v-if="records.length === 0">
              <td colspan="9">
                <div class="empty-state">
                  <div class="empty-state-icon">📋</div>
                  <p class="empty-state-text">No borrow history</p>
                  <router-link to="/user/catalogue" class="btn btn-primary btn-sm" style="margin-top: 8px;">Browse Books</router-link>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const { getBook, getBookTitle } = useLookupHelpers()

const records = computed(() => [...borrowStore.getMemberRecords(auth.currentUser?.id)].reverse())

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}
</script>

<style scoped>
.font-medium { font-weight: 500; }
.book-code { background: var(--bg); padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; }
.text-danger { color: var(--danger); font-weight: 600; }
.text-secondary { color: var(--text-light); }
</style>
