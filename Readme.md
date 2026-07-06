# LibStack - Library Management System

A modern, full-featured library management system built with **Vue 3** and **Vite**. LibStack provides separate interfaces for librarians (admin) and members (users) to manage book inventory, borrowings, renewals, and track fines with a clean, intuitive UI.

## 🎯 Overview

LibStack is a comprehensive library management application designed to streamline operations for both library staff and members. It features:

- **Dual-role interface**: Separate admin (librarian) and member (user) dashboards
- **Book management**: Add, edit, browse, and organize books by section
- **Loan management**: Issue, return, and renew books with automatic due date tracking
- **Activity logging**: Track all system activities with detailed history
- **Notifications**: Real-time alerts for overdue books and renewal reminders
- **Fine tracking**: Automatic calculation and tracking of member fines
- **Member directory**: Complete member information and borrowing history

## 🛠️ Tech Stack

- **Frontend Framework**: Vue 3 (Composition API with `<script setup>` syntax)
- **Build Tool**: Vite
- **State Management**: Pinia
- **Routing**: Vue Router
- **Styling**: CSS (with CSS custom properties for theming)
- **Storage**: Browser LocalStorage (JSON-based persistence)

## 📦 Installation

### Prerequisites
- Node.js (v14+ recommended)
- npm or yarn

### Setup

1. **Clone/Navigate to project directory**
   ```bash
   cd "c:\Users\Aman Vishwakarma\Documents\IITM Degree level\libaray"
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```
   The app will be available at `http://localhost:3000`

4. **Build for production**
   ```bash
   npm run build
   ```

5. **Preview production build**
   ```bash
   npm run preview
   ```

## 📁 Project Structure

```
src/
├── components/
│   ├── common/
│   │   ├── Navbar.vue              # Top navigation bar with user info
│   │   ├── Sidebar.vue             # Side navigation menu
│   │   ├── Modal.vue               # Reusable modal dialog component
│   │   ├── ConfirmDialog.vue       # Confirmation dialog
│   │   ├── StatsCard.vue           # Dashboard statistics card
│   │   ├── PasswordInput.vue       # Secure password input field
│   │   └── BookTable.vue           # Shared book table component
│   ├── admin/                      # Admin-specific components
│   └── user/                       # User-specific components
│
├── composables/
│   ├── useLoanHelpers.js           # Loan status checking utilities
│   ├── useLookupHelpers.js         # Book/member lookup functions
│   ├── useDateFormatting.js        # Date formatting utilities
│   └── useActivityLabels.js        # Activity label mappings
│
├── layouts/
│   ├── AdminLayout.vue             # Admin section layout
│   └── UserLayout.vue              # Member section layout
│
├── views/
│   ├── HomeView.vue                # Public landing page
│   ├── NotFoundView.vue            # 404 error page
│   ├── auth/
│   │   ├── LoginView.vue           # Login page
│   │   └── RegisterView.vue        # Member registration
│   ├── admin/
│   │   ├── AdminDashboardView.vue  # Admin overview dashboard
│   │   ├── BookCatalogueView.vue   # Book management
│   │   ├── EditBookView.vue        # Edit book details
│   │   ├── MemberDirectoryView.vue # View all members
│   │   ├── IssueBookView.vue       # Issue book to member
│   │   ├── ReturnBookView.vue      # Process book returns
│   │   ├── RenewalManagementView.vue # Manage renewal requests
│   │   ├── RemindersView.vue       # View overdue reminders
│   │   └── HistoryView.vue         # Activity history log
│   └── user/
│       ├── MemberDashboardView.vue # Member dashboard
│       ├── BookAvailabilityView.vue # Browse available books
│       ├── ActiveBorrowingsView.vue # Current active loans
│       ├── BorrowHistoryView.vue   # Past borrowing history
│       ├── RenewBookView.vue       # Renew books
│       ├── NotificationsView.vue   # Member alerts
│       └── ProfileView.vue         # Member profile
│
├── stores/                          # Pinia state management
│   ├── auth.js                     # Authentication & user state
│   ├── books.js                    # Book inventory state
│   ├── borrows.js                  # Loan management state
│   ├── notifications.js            # Notification management
│   └── activityLog.js              # Activity logging
│
├── router/
│   └── index.js                    # Vue Router configuration
│
├── assets/
│   └── styles/
│       ├── main.css                # Global styles
│       └── variables.css           # CSS custom properties
│
├── App.vue                         # Root component
├── main.js                         # Application entry point
└── index.html                      # HTML template
```

## 🔐 Authentication & Roles

LibStack has **two user roles** with distinct interfaces and permissions:

### **Librarian (Admin)**
- Dashboard with library statistics
- Full book catalog management (add, edit, delete)
- Issue and return books
- Manage member renewals
- View overdue reminders
- Access complete activity history
- Manage member directory

### **Member (User)**
- Personal dashboard with borrowing summary
- Browse available books
- View active borrowings
- Manage book renewals
- Track borrowing history
- Receive notifications for overdue/due soon books
- View personal profile and fines

**Default Test Credentials:**
- Admin: `admin` / `admin123`
- Member: `john_doe` / `password123`

## ✨ Key Features

### 📚 Book Management
- Add new books with ISBN, section, shelf number
- Edit book details
- Track available and issued copies
- Organize books by section (Science, Fiction, History, etc.)
- Search and filter books

### 📖 Loan Management
- Issue books to members with automatic due date calculation
- Track active borrowings
- Process returns with overdue tracking
- Manage renewal requests with approval workflow
- Automatic overdue detection

### 📋 Activity Logging
- Complete audit trail of all system activities
- Track issues, returns, renewals, member registrations
- Timestamp on all entries
- Admin-only access to activity history

### 🔔 Notifications
- Real-time alerts for members
- Notifications for books due soon
- Overdue book reminders
- Renewal status updates
- Unread notification tracking

### 💰 Fine Management
- Automatic fine calculation for overdue books
- Fine amount configurable (default: Rs. 5/day)
- Track fine status
- Display fine summary on dashboards

## 🎨 UI Components

### Reusable Components
- **BookTable**: Shared book display with dynamic actions (admin: edit/delete, user: read-only)
- **Modal**: Generic dialog for forms and confirmations
- **ConfirmDialog**: Two-action confirmation dialog
- **StatsCard**: Statistics display with customizable colors
- **PasswordInput**: Secure password field with toggle visibility
- **Navbar**: User profile and notifications in header
- **Sidebar**: Navigation menu with role-based routing

## 🧠 Composables (Shared Logic)

### useLoanHelpers.js
Centralized loan status checking:
- `isOverdue(record)` - Check if book is overdue
- `isDueSoon(record)` - Check if due within 3 days
- `getLoanStatusBadgeClass(record)` - Get badge styling
- `getLoanStatusLabel(record)` - Get status text

### useLookupHelpers.js
Book and member lookup functions:
- `getBook(id)` - Fetch book by ID
- `getBookTitle(id)` - Get book title
- `getMember(id)` - Fetch member details
- `getMemberName(id)` - Get member name
- `getRecord(loanId)` - Fetch loan record

### useDateFormatting.js
Date utilities:
- `formatDate(timestamp)` - Format date (YYYY-MM-DD)
- `formatTime(timestamp)` - Format time with relative display
- `formatDateTime(timestamp)` - Format date and time

### useActivityLabels.js
Activity type formatting:
- `getActivityBadgeClass(type)` - Get badge styling by activity type
- `getActivityLabel(type)` - Get human-readable activity label

## 🔄 State Management (Pinia Stores)

### auth.js
- Current user authentication
- Role management (admin/member)
- Member directory
- Login/logout functionality

### books.js
- All books inventory
- Book sections list
- Book statistics (total, available, issued)

### borrows.js
- All loan records
- Track issued, returned, renewed books
- Filter and search loans

### notifications.js
- Member notifications
- Unread status tracking
- Automatic due-soon check

### activityLog.js
- System activity records
- Activity type tracking
- Timestamp logging

## 🚀 Performance & Architecture

### Code Organization
- **Composables Pattern**: Shared utility logic in composables for code reuse
- **Component Composition**: Complex UIs broken into reusable components
- **Single Responsibility**: Each component/composable has one clear purpose

### Duplication Removal
- Book lookup functions consolidated into `useLookupHelpers`
- Loan status checking unified in `useLoanHelpers`
- BookTable component replaces duplicate table code
- Date formatting centralized in `useDateFormatting`
- ~200 lines of code duplication eliminated

### Data Persistence
- LocalStorage-based persistence
- JSON serialization for stores
- Automatic save on mutations

## 📝 Development Notes

### Adding a New View
1. Create `.vue` file in appropriate views subdirectory
2. Add route in `src/router/index.js`
3. Import necessary composables/stores
4. Use consistent naming and styling patterns

### Modifying Store Data
1. Edit relevant store file in `src/stores/`
2. Use Pinia `defineStore` and `computed` for reactive state
3. Create actions for mutations
4. Data automatically persists to LocalStorage

### Styling
- CSS custom properties defined in `src/assets/styles/variables.css`
- Scoped styles in each component
- Responsive design with flexbox
- Mobile-first approach

## 🧪 Testing the Application

### Sample Data
The app includes pre-populated sample data:
- **Books**: 12 sample books across different sections
- **Members**: 3 test members with different borrowing histories
- **Loans**: Various loan records (active, completed, overdue)
- **Activity Log**: Sample activity entries

### Key Workflows to Test

**Admin Workflow:**
1. Login as admin → View dashboard stats
2. Browse book catalogue with filters
3. Issue book to member
4. Check overdue reminders
5. Process book return

**Member Workflow:**
1. Login as member → View personal dashboard
2. Browse available books
3. View active borrowings
4. Request book renewal
5. Check notifications for overdue alerts

## 📊 Data Models

### Book Model
```javascript
{
  id: number,
  title: string,
  author: string,
  uniqueCode: string,
  section: string,
  shelfNo: number,
  totalCopies: number,
  availableCopies: number,
  coverColor: string
}
```

### Loan Record Model
```javascript
{
  id: number,
  bookId: number,
  memberId: number,
  issuedDate: string,
  dueDate: string,
  returnedDate: string | null,
  renewalCount: number,
  status: 'Active' | 'Returned' | 'Overdue'
}
```

### Member Model
```javascript
{
  id: number,
  name: string,
  email: string,
  password: string,
  memberCode: string,
  totalFines: number
}
```

## 🔗 Routing Structure

```
/ (public)
├── /login (LoginView)
├── /register (RegisterView)
├── /admin (admin routes)
│   ├── /admin/dashboard (AdminDashboardView)
│   ├── /admin/catalogue (BookCatalogueView)
│   ├── /admin/edit/:id (EditBookView)
│   ├── /admin/members (MemberDirectoryView)
│   ├── /admin/issue (IssueBookView)
│   ├── /admin/return (ReturnBookView)
│   ├── /admin/renewals (RenewalManagementView)
│   ├── /admin/reminders (RemindersView)
│   └── /admin/history (HistoryView)
└── /user (member routes)
    ├── /user/dashboard (MemberDashboardView)
    ├── /user/catalogue (BookAvailabilityView)
    ├── /user/active (ActiveBorrowingsView)
    ├── /user/history (BorrowHistoryView)
    ├── /user/renew/:id (RenewBookView)
    ├── /user/notifications (NotificationsView)
    └── /user/profile (ProfileView)
```

## 🤝 Contributing

When adding new features:
1. Follow Vue 3 Composition API conventions
2. Use `<script setup>` syntax
3. Extract shared logic into composables
4. Use existing components and patterns
5. Maintain consistent styling

## 📄 License

Internal project for IITM Degree Program.

---

**Last Updated**: 2026-07-06  
**Version**: 1.0.0  
**Framework**: Vue 3 + Vite
