<template>
  <div class="table-card card">
    <div class="table-container">
      <table>
        <thead>
          <tr>
            <th>Book Code</th>
            <th>Title</th>
            <th>Author</th>
            <th>Section</th>
            <th>Shelf No.</th>
            <th v-if="!readOnly">Copies</th>
            <th v-if="!readOnly">Available</th>
            <th>Status</th>
            <th v-if="!readOnly">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="book in books" :key="book.id">
            <td><code class="book-code">{{ book.uniqueCode }}</code></td>
            <td>
              <div class="book-cell">
                <div class="book-thumb" :style="{ background: book.coverColor }">{{ book.title[0] }}</div>
                <div>
                  <span class="book-title">{{ book.title }}</span>
                  <span class="book-desc-text">{{ book.description?.substring(0, 50) }}</span>
                </div>
              </div>
            </td>
            <td>{{ book.author }}</td>
            <td><span class="badge badge-primary">{{ book.section }}</span></td>
            <td>{{ book.shelfNo }}</td>
            <td v-if="!readOnly">{{ book.totalCopies }}</td>
            <td v-if="!readOnly">{{ book.availableCopies }}</td>
            <td>
              <span :class="book.availableCopies > 0 ? 'badge badge-success' : 'badge badge-danger'">
                {{ book.availableCopies > 0 ? 'Available' : 'Issued' }}
              </span>
            </td>
            <td v-if="!readOnly">
              <div class="action-btns">
                <button v-for="action in actions" :key="action.id" class="btn btn-ghost btn-sm" :title="action.title" @click="action.handler(book)">
                  {{ action.icon }}
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="books.length === 0">
            <td :colspan="readOnly ? 8 : 9">
              <div class="empty-state">
                <div class="empty-state-icon">📚</div>
                <p class="empty-state-text">No books found</p>
                <p class="empty-state-sub">{{ emptyMessage || 'Try a different search term.' }}</p>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
defineProps({
  books: {
    type: Array,
    required: true,
  },
  readOnly: {
    type: Boolean,
    default: false,
  },
  actions: {
    type: Array,
    default: () => [],
  },
  emptyMessage: {
    type: String,
    default: 'Try a different search term.',
  },
})
</script>

<style scoped>
.book-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.book-thumb {
  width: 36px;
  height: 48px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  font-size: 0.85rem;
  flex-shrink: 0;
}

.book-title {
  display: block;
  font-weight: 600;
  font-size: 0.88rem;
}

.book-desc-text {
  display: block;
  font-size: 0.72rem;
  color: var(--text-light);
}

.book-code {
  background: var(--bg);
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
}

.action-btns {
  display: flex;
  gap: 4px;
}
</style>
