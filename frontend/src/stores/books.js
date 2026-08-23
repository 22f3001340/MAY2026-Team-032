import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiFetch } from '../composables/api'

export const useBookStore = defineStore('books', () => {
  const books = ref([])

  const sections = computed(() => [...new Set(books.value.map(b => b.section))].sort())
  const totalBooks = computed(() => books.value.reduce((sum, b) => sum + b.totalCopies, 0))
  const availableBooks = computed(() => books.value.reduce((sum, b) => sum + b.availableCopies, 0))
  const issuedBooks = computed(() => totalBooks.value - availableBooks.value)

  async function fetchBooks() {
    try {
      // Fetch up to 1000 books to simulate the previous all-in-memory behavior
      const response = await apiFetch('/books/?limit=1000')
      if (response.ok) {
        const result = await response.json()
        books.value = result.data || []
      }
    } catch (e) {
      console.error("Failed to fetch books", e)
    }
  }

  async function addBook(book) {
    try {
      const response = await apiFetch('/books/', {
        method: 'POST',
        body: JSON.stringify(book)
      })
      if (response.ok) {
        const newBook = await response.json()
        books.value.push(newBook)
        return { success: true, book: newBook }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to add book' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  async function updateBook(id, data) {
    try {
      const response = await apiFetch(`/books/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      })
      if (response.ok) {
        const updated = await response.json()
        const idx = books.value.findIndex(b => b.id === id)
        if (idx !== -1) {
          books.value[idx] = updated
        }
        return { success: true, book: updated }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to update book' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  async function deleteBook(id) {
    try {
      const response = await apiFetch(`/books/${id}`, {
        method: 'DELETE'
      })
      if (response.ok) {
        books.value = books.value.filter(b => b.id !== id)
        return { success: true }
      } else {
        const err = await response.json()
        return { success: false, message: err.detail || 'Failed to delete book' }
      }
    } catch (e) {
      return { success: false, message: 'Network error' }
    }
  }

  // ── Item #6: Book Recommendations ────────────────────────────────────────
  const recommendations = ref([])
  const recommendationsLoading = ref(false)
  const recommendationsError = ref('')

  async function fetchRecommendations(limit = 5) {
    recommendationsLoading.value = true
    recommendationsError.value = ''
    try {
      const response = await apiFetch(`/books/recommendations?limit=${limit}`)
      if (response.ok) {
        recommendations.value = await response.json()
        if (!recommendations.value.length) {
          recommendationsError.value = 'No recommendations yet. Borrow a few books to get personalized picks.'
        }
      } else {
        recommendationsError.value = 'Failed to load recommendations. Please try again.'
      }
    } catch (e) {
      console.error('Failed to fetch recommendations', e)
      recommendationsError.value = 'Network error loading recommendations.'
    } finally {
      recommendationsLoading.value = false
    }
  }

  function getBook(id) {
    return books.value.find(b => b.id === Number(id))
  }

  function getBookByCode(code) {
    return books.value.find(b => b.uniqueCode === code)
  }

  // The frontend previously did local searching; we can still do local filtering
  // since we fetch all books, or we could call the API with ?search=query.
  // We'll stick to local filtering to preserve existing frontend component logic synchronously.
  function searchBooks(query) {
    const q = query.toLowerCase()
    return books.value.filter(b =>
      b.title.toLowerCase().includes(q) ||
      b.author.toLowerCase().includes(q) ||
      b.section.toLowerCase().includes(q) ||
      b.uniqueCode.toLowerCase().includes(q) ||
      b.shelfNo.toLowerCase().includes(q)
    )
  }

  // Locally update availability to keep UI snappy when a book is issued/returned
  function updateAvailability(bookId, delta) {
    const book = books.value.find(b => b.id === bookId)
    if (book) {
      book.availableCopies = Math.max(0, Math.min(book.totalCopies, book.availableCopies + delta))
    }
  }

  function getBookStatus(book) {
    return book.availableCopies > 0 ? 'Available' : 'Issued'
  }

  return { 
    books, sections, totalBooks, availableBooks, issuedBooks, recommendations,
    recommendationsLoading, recommendationsError,
    fetchBooks, addBook, updateBook, deleteBook, getBook, 
    getBookByCode, searchBooks, updateAvailability, getBookStatus, fetchRecommendations
  }
})
