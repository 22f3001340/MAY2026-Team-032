<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Book Catalogue</h2>
    </div>
    <div class="search-bar">
      <input v-model="query" type="text" class="form-input search-input" placeholder="Search by title, author, section, book code..." autofocus />
      <select v-model="sectionFilter" class="form-select search-filter">
        <option value="">All Sections</option>
        <option v-for="s in bookStore.sections" :key="s" :value="s">{{ s }}</option>
      </select>
    </div>

    <div class="results-info" v-if="query || sectionFilter">
      Showing {{ filteredBooks.length }} result{{ filteredBooks.length !== 1 ? 's' : '' }}
    </div>

    <BookTable :books="filteredBooks" :read-only="true" :empty-message="'Try a different search term.'" />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import BookTable from '../../components/common/BookTable.vue'
import { useBookStore } from '../../stores/books'

const bookStore = useBookStore()
const route = useRoute()
const query = ref(route.query.q || '')
const sectionFilter = ref('')

const filteredBooks = computed(() => {
  let results = bookStore.books
  if (query.value) results = bookStore.searchBooks(query.value)
  if (sectionFilter.value) results = results.filter(b => b.section === sectionFilter.value)
  return results
})
</script>

<style scoped>
.search-bar { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; }
.search-input { flex: 1; min-width: 280px; font-size: 1rem; padding: 12px 16px; }
.search-filter { width: 180px; }
.results-info { margin-bottom: 12px; color: var(--text-secondary); font-size: 0.9rem; }
</style>
