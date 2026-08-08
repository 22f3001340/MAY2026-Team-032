<template>
  <div class="landing-page">
    <!-- Navbar -->
    <nav class="landing-nav">
      <div class="nav-container">
        <div class="nav-brand">
          <span class="nav-logo">📖</span>
          <span class="nav-name">LibStack</span>
        </div>
        <div class="nav-links">
          <a href="#features" class="nav-link">Features</a>
          <a href="#how-it-works" class="nav-link">How It Works</a>
          <a href="#stats" class="nav-link">About</a>
        </div>
        <div class="nav-actions">
          <router-link to="/login" class="btn btn-ghost">Sign In</router-link>
          <router-link to="/register" class="btn btn-primary">Register</router-link>
        </div>
      </div>
    </nav>

    <!-- Hero -->
    <section class="hero">
      <div class="hero-container">
        <div class="hero-content">
          <span class="hero-badge">📚 Community Library Platform</span>
          <h1 class="hero-title">Your Library,<br/><span class="hero-highlight">Digitized.</span></h1>
          <p class="hero-subtitle">
            Move from paper logs and manual registers to a smart, digital library management system.
            Track books, manage members, and automate fines — all in one place.
          </p>
          <div class="hero-actions">
            <router-link to="/login" class="btn btn-primary btn-lg">Get Started →</router-link>
            <router-link to="/register" class="btn btn-outline btn-lg">Create Account</router-link>
          </div>
          <div class="hero-stats-row">
            <div class="hero-stat"><strong>500+</strong> Books</div>
            <div class="hero-stat-divider"></div>
            <div class="hero-stat"><strong>200+</strong> Members</div>
            <div class="hero-stat-divider"></div>
            <div class="hero-stat"><strong>Zero</strong> Paperwork</div>
          </div>
        </div>
        <div class="hero-visual">
          <div class="hero-card hero-card-1">📚</div>
          <div class="hero-card hero-card-2">✅</div>
          <div class="hero-card hero-card-3">🔔</div>
          <div class="hero-book-stack">
            <div class="book book-1"></div>
            <div class="book book-2"></div>
            <div class="book book-3"></div>
            <div class="book book-4"></div>
            <div class="book book-5"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- Features -->
    <section id="features" class="features-section">
      <div class="section-container">
        <span class="section-tag">Features</span>
        <h2 class="section-title">Everything you need to manage a library</h2>
        <p class="section-subtitle">A complete digital solution for community libraries, college libraries, and reading rooms.</p>
        <div class="features-grid">
          <div v-for="feature in features" :key="feature.title" class="feature-card">
            <div class="feature-icon" :style="{ background: feature.color + '15', color: feature.color }">{{ feature.icon }}</div>
            <h3 class="feature-title">{{ feature.title }}</h3>
            <p class="feature-desc">{{ feature.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- How It Works -->
    <section id="how-it-works" class="how-section">
      <div class="section-container">
        <span class="section-tag">How It Works</span>
        <h2 class="section-title">Three simple steps</h2>
        <p class="section-subtitle">Get started in minutes — no training required.</p>
        <div class="steps-grid">
          <div v-for="(step, idx) in steps" :key="idx" class="step-card">
            <div class="step-number">{{ idx + 1 }}</div>
            <h3 class="step-title">{{ step.title }}</h3>
            <p class="step-desc">{{ step.desc }}</p>
          </div>
          <div class="step-arrow">→</div>
        </div>
      </div>
    </section>

    <!-- Stats Bar -->
    <section id="stats" class="stats-bar-section">
      <div class="section-container">
        <div class="stats-bar">
          <div class="stat-item">
            <span class="stat-icon">📚</span>
            <span class="stat-value">12+</span>
            <span class="stat-label">Books Catalogued</span>
          </div>
          <div class="stat-item">
            <span class="stat-icon">👥</span>
            <span class="stat-value">4+</span>
            <span class="stat-label">Active Members</span>
          </div>
          <div class="stat-item">
            <span class="stat-icon">📖</span>
            <span class="stat-value">Zero</span>
            <span class="stat-label">Paper Registers</span>
          </div>
          <div class="stat-item">
            <span class="stat-icon">💰</span>
            <span class="stat-value">Auto</span>
            <span class="stat-label">Fine Tracking</span>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta-section">
      <div class="section-container">
        <div class="cta-card">
          <h2 class="cta-title">Ready to go digital?</h2>
          <p class="cta-subtitle">Join LibStack today and manage your library the smart way.</p>
          <div class="cta-actions">
            <router-link to="/register" class="btn btn-primary btn-lg">Create Free Account</router-link>
            <router-link to="/login" class="btn btn-ghost btn-lg">Sign In →</router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="landing-footer">
      <div class="footer-container">
        <div class="footer-brand">
          <span class="footer-logo">📖</span>
          <span class="footer-name">LibStack</span>
          <p class="footer-tagline">Community Library Management Platform</p>
        </div>
        <div class="footer-links">
          <router-link to="/" class="footer-link">Home</router-link>
          <router-link to="/login" class="footer-link">Sign In</router-link>
          <router-link to="/register" class="footer-link">Register</router-link>
        </div>
        <div class="footer-bottom">
          <p>Built with Vue.js · Community Library Project</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
const features = [
  { icon: '📊', title: 'Real-Time Availability', desc: 'Check book status instantly — see which books are available or issued.', color: '#2563eb' },
  { icon: '💰', title: 'Automated Fine Calculation', desc: 'Fines are calculated automatically based on overdue days. No manual tracking.', color: '#16a34a' },
  { icon: '🔄', title: 'Smart Renewals', desc: 'Members can request due date extensions online. Admin approves with one click.', color: '#8b5cf6' },
  { icon: '🔔', title: 'Due Date Reminders', desc: 'Automatic alerts sent 2 days before due date. Never miss a return deadline.', color: '#d97706' },
  { icon: '📍', title: 'Book Location Mapping', desc: 'Find any book by section and shelf number. No more wandering the aisles.', color: '#0891b2' },
  { icon: '📋', title: 'Member Dashboard', desc: 'Track active borrowings, history, fines, and renewal requests in one place.', color: '#dc2626' },
]

const steps = [
  { title: 'Browse the Catalog', desc: 'Search by title, author, section, or book code to find what you need.' },
  { title: 'Borrow a Book', desc: 'Admin issues the book — status flips to "Issued" and loan is recorded.' },
  { title: 'Track, Renew & Return', desc: 'View due dates, request renewals, and return when done. Fines auto-calculated.' },
]
</script>

<style scoped>
.landing-page { font-family: 'Inter', sans-serif; }

/* Nav */
.landing-nav {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  background: rgba(255, 255, 255, 0.92); backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-light); height: 64px;
}
.nav-container {
  max-width: 1200px; margin: 0 auto; padding: 0 24px;
  display: flex; align-items: center; justify-content: space-between; height: 100%;
}
.nav-brand { display: flex; align-items: center; gap: 10px; }
.nav-logo { font-size: 1.5rem; }
.nav-name { font-size: 1.2rem; font-weight: 700; color: var(--text); }
.nav-links { display: flex; gap: 28px; }
.nav-link {
  font-size: 0.9rem; font-weight: 500; color: var(--text-secondary);
  transition: color var(--transition);
}
.nav-link:hover { color: var(--primary); }
.nav-actions { display: flex; gap: 8px; align-items: center; }

/* Hero */
.hero {
  padding: 120px 24px 80px; background: linear-gradient(180deg, #f0f7ff 0%, #ffffff 100%);
  overflow: hidden;
}
.hero-container {
  max-width: 1200px; margin: 0 auto;
  display: grid; grid-template-columns: 1fr 1fr; gap: 48px; align-items: center;
}
.hero-badge {
  display: inline-block; padding: 6px 14px; background: var(--primary-light);
  color: var(--primary); border-radius: 20px; font-size: 0.82rem; font-weight: 600; margin-bottom: 16px;
}
.hero-title { font-size: 3.2rem; font-weight: 800; line-height: 1.15; color: var(--text); margin-bottom: 16px; }
.hero-highlight { color: var(--primary); }
.hero-subtitle { font-size: 1.1rem; color: var(--text-secondary); line-height: 1.7; margin-bottom: 28px; max-width: 480px; }
.hero-actions { display: flex; gap: 12px; margin-bottom: 32px; }
.hero-stats-row { display: flex; align-items: center; gap: 20px; }
.hero-stat { font-size: 0.88rem; color: var(--text-secondary); }
.hero-stat strong { color: var(--text); font-weight: 700; }
.hero-stat-divider { width: 1px; height: 24px; background: var(--border); }

.hero-visual {
  position: relative; height: 400px; display: flex; align-items: center; justify-content: center;
}
.hero-card {
  position: absolute; width: 64px; height: 64px; border-radius: 16px;
  display: flex; align-items: center; justify-content: center; font-size: 1.6rem;
  box-shadow: var(--shadow-lg); animation: float 3s ease-in-out infinite;
}
.hero-card-1 { background: var(--primary-light); top: 40px; right: 60px; animation-delay: 0s; }
.hero-card-2 { background: var(--success-light); bottom: 80px; right: 20px; animation-delay: 1s; }
.hero-card-3 { background: var(--warning-light); top: 120px; left: 40px; animation-delay: 2s; }

.hero-book-stack { position: relative; width: 160px; height: 200px; }
.book {
  position: absolute; width: 100px; height: 14px; border-radius: 4px;
  left: 50%; transform: translateX(-50%);
}
.book-1 { background: #3b82f6; bottom: 0; }
.book-2 { background: #10b981; bottom: 20px; width: 90px; }
.book-3 { background: #f59e0b; bottom: 40px; width: 110px; }
.book-4 { background: #8b5cf6; bottom: 60px; width: 85px; }
.book-5 { background: #ef4444; bottom: 80px; width: 95px; }

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-12px); }
}

/* Sections */
.section-container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }
.section-tag {
  display: inline-block; padding: 4px 12px; background: var(--primary-light);
  color: var(--primary); border-radius: 20px; font-size: 0.75rem; font-weight: 600;
  text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 12px;
}
.section-title { font-size: 2rem; font-weight: 700; color: var(--text); margin-bottom: 8px; }
.section-subtitle { font-size: 1rem; color: var(--text-secondary); margin-bottom: 40px; max-width: 520px; }

/* Features */
.features-section { padding: 80px 24px; background: #fff; }
.features-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.feature-card {
  padding: 28px 24px; border-radius: var(--radius-lg);
  border: 1px solid var(--border-light); background: var(--bg-card);
  transition: transform var(--transition), box-shadow var(--transition);
}
.feature-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-md); }
.feature-icon {
  width: 52px; height: 52px; border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  font-size: 1.4rem; margin-bottom: 16px;
}
.feature-title { font-size: 1.05rem; font-weight: 600; margin-bottom: 8px; }
.feature-desc { font-size: 0.88rem; color: var(--text-secondary); line-height: 1.6; }

/* How It Works */
.how-section { padding: 80px 24px; background: var(--bg); }
.steps-grid { display: flex; align-items: center; gap: 20px; }
.step-card {
  flex: 1; padding: 28px 24px; background: var(--bg-card);
  border-radius: var(--radius-lg); border: 1px solid var(--border-light); text-align: center;
}
.step-number {
  width: 44px; height: 44px; border-radius: 50%; background: var(--primary);
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 1.1rem; margin: 0 auto 14px;
}
.step-title { font-size: 1.05rem; font-weight: 600; margin-bottom: 6px; }
.step-desc { font-size: 0.85rem; color: var(--text-secondary); line-height: 1.5; }
.step-arrow { font-size: 1.5rem; color: var(--text-light); font-weight: 300; flex-shrink: 0; }

/* Stats Bar */
.stats-bar-section { padding: 60px 24px; background: var(--bg-sidebar); }
.stats-bar { display: flex; justify-content: space-around; }
.stat-item { text-align: center; color: #fff; }
.stat-icon { display: block; font-size: 1.5rem; margin-bottom: 8px; }
.stat-value { display: block; font-size: 1.8rem; font-weight: 800; }
.stat-label { display: block; font-size: 0.82rem; color: var(--text-sidebar); margin-top: 4px; }

/* CTA */
.cta-section { padding: 80px 24px; background: #fff; }
.cta-card {
  text-align: center; padding: 48px 32px; border-radius: var(--radius-xl);
  background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%); color: #fff;
}
.cta-title { font-size: 2rem; font-weight: 700; margin-bottom: 8px; }
.cta-subtitle { font-size: 1rem; opacity: 0.85; margin-bottom: 28px; }
.cta-actions { display: flex; gap: 12px; justify-content: center; }
.cta-actions .btn-primary { background: #fff; color: var(--primary); }
.cta-actions .btn-primary:hover { background: #f0f0f0; }
.cta-actions .btn-ghost { color: #fff; border: 1px solid rgba(255,255,255,0.4); }
.cta-actions .btn-ghost:hover { background: rgba(255,255,255,0.1); }

/* Footer */
.landing-footer { padding: 40px 24px; background: var(--bg); border-top: 1px solid var(--border-light); }
.footer-container { max-width: 1200px; margin: 0 auto; text-align: center; }
.footer-brand { margin-bottom: 16px; }
.footer-logo { font-size: 1.3rem; }
.footer-name { font-size: 1.1rem; font-weight: 700; margin-left: 6px; }
.footer-tagline { font-size: 0.82rem; color: var(--text-light); margin-top: 4px; }
.footer-links { display: flex; justify-content: center; gap: 24px; margin-bottom: 20px; }
.footer-link { font-size: 0.88rem; color: var(--text-secondary); transition: color var(--transition); }
.footer-link:hover { color: var(--primary); }
.footer-bottom { font-size: 0.78rem; color: var(--text-light); }

/* Responsive */
@media (max-width: 900px) {
  .hero-container { grid-template-columns: 1fr; text-align: center; }
  .hero-subtitle { max-width: 100%; }
  .hero-actions { justify-content: center; }
  .hero-stats-row { justify-content: center; }
  .hero-visual { display: none; }
  .features-grid { grid-template-columns: repeat(2, 1fr); }
  .steps-grid { flex-direction: column; }
  .step-arrow { transform: rotate(90deg); }
  .nav-links { display: none; }
}
@media (max-width: 600px) {
  .hero-title { font-size: 2.2rem; }
  .features-grid { grid-template-columns: 1fr; }
  .stats-bar { flex-wrap: wrap; gap: 24px; }
  .stat-item { width: 45%; }
}
</style>
