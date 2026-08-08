// Composable for shared lookup helpers across views
import { useBookStore } from '../stores/books'
import { useAuthStore } from '../stores/auth'
import { useBorrowStore } from '../stores/borrows'

export function useLookupHelpers() {
  const bookStore = useBookStore()
  const authStore = useAuthStore()
  const borrowStore = useBorrowStore()

  // Get book object by ID
  function getBook(id) {
    return bookStore.getBook(id)
  }

  // Get book title by ID
  function getBookTitle(id) {
    return bookStore.getBook(id)?.title || 'Unknown'
  }

  // Get member/user name by ID
  function getMemberName(id) {
    return authStore.getMember(id)?.name || 'Unknown'
  }

  // Get member code by ID
  function getMemberCode(id) {
    return authStore.getMember(id)?.memberCode || ''
  }

  // Get loan record by ID
  function getRecord(loanId) {
    return borrowStore.records.find(r => r.id === loanId)
  }

  // Get member object by ID
  function getMember(id) {
    return authStore.getMember(id)
  }

  return {
    getBook,
    getBookTitle,
    getMemberName,
    getMemberCode,
    getRecord,
    getMember,
  }
}
