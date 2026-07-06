import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const STORAGE_KEY = 'libraryBooks'

const defaultBooks = [
  { id: 1, title: 'The Great Gatsby', author: 'F. Scott Fitzgerald', uniqueCode: 'BK001', section: 'Fiction', shelfNo: 'A-1', totalCopies: 3, availableCopies: 2, description: 'A novel about the American dream set in the Jazz Age.', coverColor: '#3b82f6' },
  { id: 2, title: 'To Kill a Mockingbird', author: 'Harper Lee', uniqueCode: 'BK002', section: 'Fiction', shelfNo: 'A-2', totalCopies: 4, availableCopies: 3, description: 'A story of racial injustice in the American South.', coverColor: '#10b981' },
  { id: 3, title: 'A Brief History of Time', author: 'Stephen Hawking', uniqueCode: 'BK003', section: 'Science', shelfNo: 'B-1', totalCopies: 2, availableCopies: 1, description: 'An exploration of cosmology and the nature of time.', coverColor: '#8b5cf6' },
  { id: 4, title: 'Sapiens', author: 'Yuval Noah Harari', uniqueCode: 'BK004', section: 'History', shelfNo: 'C-1', totalCopies: 3, availableCopies: 3, description: 'A brief history of humankind.', coverColor: '#f59e0b' },
  { id: 5, title: 'The Alchemist', author: 'Paulo Coelho', uniqueCode: 'BK005', section: 'Fiction', shelfNo: 'A-3', totalCopies: 2, availableCopies: 2, description: 'A philosophical book about following your dreams.', coverColor: '#ef4444' },
  { id: 6, title: 'Clean Code', author: 'Robert C. Martin', uniqueCode: 'BK006', section: 'Technology', shelfNo: 'D-1', totalCopies: 3, availableCopies: 2, description: 'A handbook of agile software craftsmanship.', coverColor: '#06b6d4' },
  { id: 7, title: 'Atomic Habits', author: 'James Clear', uniqueCode: 'BK007', section: 'Self-Help', shelfNo: 'E-1', totalCopies: 5, availableCopies: 4, description: 'An easy and proven way to build good habits.', coverColor: '#84cc16' },
  { id: 8, title: 'Thinking, Fast and Slow', author: 'Daniel Kahneman', uniqueCode: 'BK008', section: 'Psychology', shelfNo: 'F-1', totalCopies: 2, availableCopies: 2, description: 'A groundbreaking tour of the mind.', coverColor: '#ec4899' },
  { id: 9, title: 'The Origin of Species', author: 'Charles Darwin', uniqueCode: 'BK009', section: 'Science', shelfNo: 'B-2', totalCopies: 2, availableCopies: 2, description: 'The foundation of evolutionary biology.', coverColor: '#78716c' },
  { id: 10, title: '1984', author: 'George Orwell', uniqueCode: 'BK010', section: 'Fiction', shelfNo: 'A-4', totalCopies: 3, availableCopies: 2, description: 'A dystopian social science fiction novel.', coverColor: '#dc2626' },
  { id: 11, title: 'The Da Vinci Code', author: 'Dan Brown', uniqueCode: 'BK011', section: 'Fiction', shelfNo: 'A-5', totalCopies: 2, availableCopies: 1, description: 'A mystery thriller novel.', coverColor: '#7c3aed' },
  { id: 12, title: 'Wings of Fire', author: 'A.P.J. Abdul Kalam', uniqueCode: 'BK012', section: 'Biography', shelfNo: 'G-1', totalCopies: 3, availableCopies: 3, description: 'An autobiography of India\'s missile man.', coverColor: '#ea580c' },
]

export const useBookStore = defineStore('books', () => {
  const books = ref(JSON.parse(localStorage.getItem(STORAGE_KEY)) || defaultBooks)

  const sections = computed(() => [...new Set(books.value.map(b => b.section))].sort())
  const totalBooks = computed(() => books.value.reduce((sum, b) => sum + b.totalCopies, 0))
  const availableBooks = computed(() => books.value.reduce((sum, b) => sum + b.availableCopies, 0))
  const issuedBooks = computed(() => totalBooks.value - availableBooks.value)

  function persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(books.value))
  }

  function addBook(book) {
    const newBook = { ...book, id: Date.now() }
    books.value.push(newBook)
    persist()
    return newBook
  }

  function updateBook(id, data) {
    const idx = books.value.findIndex(b => b.id === id)
    if (idx !== -1) {
      books.value[idx] = { ...books.value[idx], ...data }
      persist()
    }
  }

  function deleteBook(id) {
    books.value = books.value.filter(b => b.id !== id)
    persist()
  }

  function getBook(id) {
    return books.value.find(b => b.id === Number(id))
  }

  function getBookByCode(code) {
    return books.value.find(b => b.uniqueCode === code)
  }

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

  function updateAvailability(bookId, delta) {
    const book = books.value.find(b => b.id === bookId)
    if (book) {
      book.availableCopies = Math.max(0, Math.min(book.totalCopies, book.availableCopies + delta))
      persist()
    }
  }

  function getBookStatus(book) {
    return book.availableCopies > 0 ? 'Available' : 'Issued'
  }

  return { books, sections, totalBooks, availableBooks, issuedBooks, addBook, updateBook, deleteBook, getBook, getBookByCode, searchBooks, updateAvailability, getBookStatus }
})
