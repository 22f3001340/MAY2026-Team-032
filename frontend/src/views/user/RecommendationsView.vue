<template>
  <div class="page-container">
    <div class="rec-hero">
      <div class="rec-hero-text">
        <span class="rec-eyebrow">Smart Picks · SentenceTransformer Engine</span>
        <h2 class="page-title">✨ Recommended for You</h2>
        <p class="page-sub">
          Handpicked for you based on your borrowing history — similar titles, authors, and sections.
        </p>
      </div>
      <button
        class="btn btn-primary btn-sm rec-refresh"
        :disabled="bookStore.recommendationsLoading"
        @click="refresh"
      >
        <svg v-if="!bookStore.recommendationsLoading" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 12a9 9 0 1 1-2.64-6.36" />
          <path d="M21 3v6h-6" />
        </svg>
        <span class="spinner" v-else></span>
        {{ bookStore.recommendationsLoading ? 'Refreshing…' : 'Refresh' }}
      </button>
    </div>

    <!-- Loading skeletons -->
    <div v-if="bookStore.recommendationsLoading" class="rec-grid">
      <div v-for="i in 8" :key="i" class="rec-card skeleton-card">
        <div class="skeleton skeleton-cover"></div>
        <div class="skeleton skeleton-line" style="width: 80%;"></div>
        <div class="skeleton skeleton-line" style="width: 55%;"></div>
        <div class="skeleton skeleton-line" style="width: 40%;"></div>
      </div>
    </div>

    <!-- Error state -->
    <div v-else-if="bookStore.recommendationsError" class="rec-state">
      <div class="rec-state-icon">📚</div>
      <p class="rec-state-title">{{ bookStore.recommendationsError }}</p>
      <button class="btn btn-ghost btn-sm" @click="refresh">Try again</button>
    </div>

    <!-- Empty state -->
    <div v-else-if="bookStore.recommendations.length === 0" class="rec-state">
      <div class="rec-state-icon">🌱</div>
      <p class="rec-state-title">No recommendations yet</p>
      <p class="rec-state-sub">Borrow a few books and we'll suggest titles you'll love.</p>
      <router-link to="/user/catalogue" class="btn btn-primary btn-sm" style="margin-top: 12px;">Browse Books</router-link>
    </div>

    <!-- Recommendation cards -->
    <div v-else class="rec-grid">
      <div v-for="book in bookStore.recommendations" :key="book.id" class="rec-card" @click="openBook(book)">
        <div class="rec-cover" :style="{ background: coverGradient(book) }">
          <span class="rec-cover-spine"></span>
          <span class="rec-cover-letter">{{ book.title[0] }}</span>
          <span class="rec-cover-section">{{ book.section }}</span>
        </div>
        <div class="rec-body">
          <h3 class="rec-title">{{ book.title }}</h3>
          <p class="rec-author">by {{ book.author }}</p>
          <div class="rec-meta">
            <span class="badge badge-primary">{{ book.section }}</span>
            <span class="rec-shelf">Shelf {{ book.shelfNo }}</span>
          </div>
          <span :class="book.availableCopies > 0 ? 'badge badge-success' : 'badge badge-danger'" class="rec-status">
            {{ book.availableCopies > 0 ? `${book.availableCopies} available` : 'Currently issued' }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useBookStore } from '../../stores/books'

const bookStore = useBookStore()
const router = useRouter()

const coverPalette = [
  ['#2563eb', '#7c3aed'],
  ['#0ea5e9', '#2563eb'],
  ['#f59e0b', '#ef4444'],
  ['#10b981', '#0d9488'],
  ['#ec4899', '#8b5cf6'],
  ['#f43f5e', '#dc2626'],
  ['#06b6d4', '#0891b2'],
  ['#84cc16', '#65a30d'],
  ['#8b5cf6', '#6366f1'],
  ['#f97316', '#db2777'],
]

function hashString(str) {
  let h = 0
  for (let i = 0; i < str.length; i++) {
    h = ((h << 5) - h + str.charCodeAt(i)) | 0
  }
  return h
}

function coverGradient(book) {
  const palette = coverPalette[Math.abs(hashString(book.title + book.section)) % coverPalette.length]
  return `linear-gradient(135deg, ${palette[0]}, ${palette[1]})`
}

function openBook(book) {
  router.push({ path: '/user/catalogue', query: { q: book.title } })
}

onMounted(() => {
  bookStore.fetchRecommendations(8)
})

function refresh() {
  bookStore.fetchRecommendations(8)
}
</script>

<style scoped>
.rec-hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding: 24px 28px;
  margin-bottom: 24px;
  border-radius: var(--radius-lg);
  background:
    radial-gradient(600px 180px at 85% 0%, rgba(124, 58, 237, 0.14), transparent 60%),
    linear-gradient(135deg, #eef2ff, #fdf4ff);
  border: 1px solid #e4e4f0;
}
.rec-hero-text { min-width: 0; }
.rec-eyebrow {
  display: inline-block;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--primary);
  background: var(--primary-light);
  padding: 4px 10px;
  border-radius: 999px;
  margin-bottom: 10px;
}
.rec-hero .page-title { font-size: 1.6rem; margin-bottom: 4px; }
.rec-sub, .page-sub { color: var(--text-secondary); font-size: 0.92rem; max-width: 560px; }
.rec-refresh {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 9px 16px;
  border-radius: 999px;
  font-weight: 600;
  box-shadow: var(--shadow-md);
}
.rec-refresh:disabled { opacity: 0.6; cursor: not-allowed; }
.spinner {
  width: 14px; height: 14px; border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.35); border-top-color: #fff;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.rec-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 20px;
}

.rec-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  cursor: pointer;
  transition: transform var(--transition), box-shadow var(--transition), border-color var(--transition);
  box-shadow: var(--shadow-sm);
}
.rec-card:hover {
  transform: translateY(-5px);
  border-color: var(--primary);
  box-shadow: var(--shadow-lg);
}

.rec-cover {
  position: relative;
  height: 170px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}
.rec-cover-spine {
  position: absolute;
  top: 0; bottom: 0; left: 0;
  width: 12px;
  background: rgba(0, 0, 0, 0.18);
  border-right: 1px solid rgba(255, 255, 255, 0.15);
}
.rec-cover-letter {
  font-size: 3.4rem;
  font-weight: 800;
  color: rgba(255, 255, 255, 0.95);
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.25);
  line-height: 1;
}
.rec-cover-section {
  position: absolute;
  right: 10px; bottom: 10px;
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: rgba(255, 255, 255, 0.9);
  background: rgba(0, 0, 0, 0.22);
  padding: 3px 8px;
  border-radius: 999px;
  backdrop-filter: blur(2px);
}

.rec-body {
  padding: 14px 16px 16px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex: 1;
}
.rec-title {
  font-size: 0.98rem;
  font-weight: 700;
  line-height: 1.3;
  color: var(--text);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.rec-author {
  font-size: 0.78rem;
  color: var(--text-secondary);
}
.rec-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 2px;
}
.rec-shelf {
  font-size: 0.68rem;
  color: var(--text-light);
}
.rec-status {
  align-self: flex-start;
  font-size: 0.68rem;
  margin-top: 2px;
}

/* States */
.rec-state {
  text-align: center;
  padding: 60px 20px;
  background: var(--bg-card);
  border: 1px dashed var(--border);
  border-radius: var(--radius-lg);
}
.rec-state-icon { font-size: 3rem; margin-bottom: 12px; }
.rec-state-title { font-weight: 700; font-size: 1.05rem; margin-bottom: 4px; }
.rec-state-sub { color: var(--text-secondary); font-size: 0.88rem; }

/* Skeletons */
.skeleton-card { cursor: default; padding: 14px 16px; gap: 10px; display: flex; flex-direction: column; }
.skeleton {
  background: linear-gradient(90deg, var(--border-light) 25%, #eef2f7 50%, var(--border-light) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
  border-radius: var(--radius-sm);
}
.skeleton-cover { height: 170px; margin: -14px -16px 4px; border-radius: 0; }
.skeleton-line { height: 14px; }
@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

@media (max-width: 640px) {
  .rec-hero { padding: 20px; }
  .rec-grid { grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 14px; }
  .rec-cover { height: 140px; }
}
</style>