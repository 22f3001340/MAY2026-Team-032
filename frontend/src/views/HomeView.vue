<template>
  <div class="landing-page">
    <!-- Navbar -->
    <nav class="landing-nav">
      <div class="nav-container">
        <router-link to="/" class="nav-brand">
          <span class="nav-logo">📖</span>
          <span class="nav-name">LibStack</span>
        </router-link>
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
      <div class="hero-blob hero-blob-1"></div>
      <div class="hero-blob hero-blob-2"></div>
      <div class="hero-container">
        <div class="hero-content">
          <span class="hero-badge">
            <span class="badge-dot"></span>
            Community Library Platform
          </span>
          <h1 class="hero-title">
            Your Library,<br />
            <span class="hero-highlight">Digitized.</span>
          </h1>
          <p class="hero-subtitle">
            Move from paper logs and manual registers to a smart, digital library management system.
            Track books, manage members, and automate fines — all in one place.
          </p>
          <div class="hero-actions">
            <router-link to="/register" class="btn btn-primary btn-lg">Get Started</router-link>
            <router-link to="/login" class="btn btn-outline btn-lg">
              Sign In
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14" /><path d="M12 5l7 7-7 7" /></svg>
            </router-link>
          </div>
          <div class="hero-points">
            <span class="hero-point"><span class="point-check">✓</span> No setup fees</span>
            <span class="hero-point"><span class="point-check">✓</span> Works on any device</span>
            <span class="hero-point"><span class="point-check">✓</span> Free for community libraries</span>
          </div>
        </div>

        <div class="hero-visual">
          <div class="mock-card">
            <div class="mock-card-head">
              <div class="mock-brand">
                <span class="mock-logo">📖</span>
                <div>
                  <span class="mock-brand-name">LibStack</span>
                  <span class="mock-brand-sub">Library Assistant</span>
                </div>
              </div>
              <span class="mock-online"><span class="online-dot"></span> Online</span>
            </div>
            <div class="mock-body">
              <div class="mock-row">
                <span class="mock-thumb t1">JS</span>
                <div class="mock-row-main">
                  <span class="mock-title">JavaScript Basics</span>
                  <span class="mock-sub">Shelf A-1 · Science</span>
                </div>
                <span class="mock-badge avail">Available</span>
              </div>
              <div class="mock-row">
                <span class="mock-thumb t2">AI</span>
                <div class="mock-row-main">
                  <span class="mock-title">Intro to AI</span>
                  <span class="mock-sub">Shelf B-3 · Science</span>
                </div>
                <span class="mock-badge out">Issued</span>
              </div>
              <div class="mock-row">
                <span class="mock-thumb t3">HN</span>
                <div class="mock-row-main">
                  <span class="mock-title">The Hidden World</span>
                  <span class="mock-sub">Shelf C-2 · Fiction</span>
                </div>
                <span class="mock-badge avail">Available</span>
              </div>
            </div>
            <div class="mock-card-foot">
              <span class="mock-notif">
                <span class="notif-icon">🔔</span>
                Return reminder sent to Rahul
              </span>
            </div>
          </div>

          <div class="float-chip chip-1">
            <span class="chip-emoji">✅</span>
            <div class="chip-text"><strong>Book Issued</strong><span>Just now</span></div>
          </div>
          <div class="float-chip chip-2">
            <span class="chip-emoji">💰</span>
            <div class="chip-text"><strong>Fine Collected</strong><span>Rs. 20</span></div>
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
            <div class="feature-icon" :style="{ background: feature.color + '14', color: feature.color }">{{ feature.icon }}</div>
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
          <div v-if="steps.length" class="step-arrow">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14" /><path d="M12 5l7 7-7 7" /></svg>
          </div>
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
            <router-link to="/login" class="btn btn-ghost btn-lg">Sign In</router-link>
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
.landing-page { font-family: 'Inter', sans-serif; overflow-x: hidden; }

/* ── Nav ─────────────────────────────── */
.landing-nav {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  background: rgba(255, 255, 255, 0.85); backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--border-light); height: 64px;
}
.nav-container {
  max-width: 1200px; margin: 0 auto; padding: 0 24px;
  display: flex; align-items: center; justify-content: space-between; height: 100%;
}
.nav-brand { display: flex; align-items: center; gap: 10px; }
.nav-logo {
  width: 34px; height: 34px; border-radius: 9px;
  background: linear-gradient(135deg, #2563eb, #7c3aed); color: #fff;
  display: flex; align-items: center; justify-content: center; font-size: 1rem;
  box-shadow: 0 3px 10px rgba(37, 99, 235, 0.3);
}
.nav-name { font-size: 1.2rem; font-weight: 800; color: var(--text); letter-spacing: -0.01em; }
.nav-links { display: flex; gap: 28px; }
.nav-link {
  font-size: 0.9rem; font-weight: 500; color: var(--text-secondary);
  transition: color var(--transition); position: relative;
}
.nav-link::after {
  content: ''; position: absolute; left: 0; right: 100%; bottom: -4px; height: 2px;
  background: var(--primary); border-radius: 2px; transition: right 0.25s ease;
}
.nav-link:hover { color: var(--primary); }
.nav-link:hover::after { right: 0; }
.nav-actions { display: flex; gap: 8px; align-items: center; }

/* ── Hero ────────────────────────────── */
.hero {
  position: relative; padding: 130px 24px 90px;
  background: linear-gradient(180deg, #eef4ff 0%, #ffffff 70%);
  overflow: hidden;
}
.hero-blob { position: absolute; border-radius: 50%; filter: blur(70px); opacity: 0.5; pointer-events: none; }
.hero-blob-1 { width: 420px; height: 420px; background: #c7d7ff; top: -120px; right: -100px; }
.hero-blob-2 { width: 360px; height: 360px; background: #e4d4ff; bottom: -140px; left: -80px; }

.hero-container {
  position: relative; max-width: 1200px; margin: 0 auto;
  display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 48px; align-items: center;
}
.hero-badge {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 14px; background: rgba(37, 99, 235, 0.1);
  color: var(--primary); border-radius: 20px; font-size: 0.82rem; font-weight: 600; margin-bottom: 18px;
}
.badge-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--success); box-shadow: 0 0 0 3px var(--success-light); }
.hero-title { font-size: 3.3rem; font-weight: 800; line-height: 1.1; color: var(--text); margin-bottom: 16px; letter-spacing: -0.02em; }
.hero-highlight {
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-subtitle { font-size: 1.08rem; color: var(--text-secondary); line-height: 1.7; margin-bottom: 28px; max-width: 480px; }
.hero-actions { display: flex; gap: 12px; margin-bottom: 26px; flex-wrap: wrap; }
.hero-actions .btn-outline { display: inline-flex; align-items: center; gap: 8px; }
.hero-points { display: flex; flex-wrap: wrap; gap: 18px; }
.hero-point { display: inline-flex; align-items: center; gap: 7px; font-size: 0.82rem; color: var(--text-secondary); }
.point-check {
  width: 18px; height: 18px; border-radius: 50%; flex-shrink: 0;
  background: var(--success-light); color: var(--success);
  display: flex; align-items: center; justify-content: center; font-size: 0.65rem; font-weight: 800;
}

/* Hero visual */
.hero-visual { position: relative; display: flex; align-items: center; justify-content: center; min-height: 420px; }
.mock-card {
  width: 340px; border-radius: 18px; background: #fff;
  box-shadow: 0 24px 60px rgba(30, 41, 59, 0.16);
  border: 1px solid var(--border-light); overflow: hidden;
  animation: cardFloat 5s ease-in-out infinite;
}
@keyframes cardFloat { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-10px); } }
.mock-card-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 16px; border-bottom: 1px solid var(--border-light);
}
.mock-brand { display: flex; align-items: center; gap: 10px; }
.mock-logo {
  width: 30px; height: 30px; border-radius: 8px;
  background: linear-gradient(135deg, #2563eb, #7c3aed); color: #fff;
  display: flex; align-items: center; justify-content: center; font-size: 0.9rem;
}
.mock-brand-name { display: block; font-size: 0.85rem; font-weight: 700; line-height: 1.1; }
.mock-brand-sub { display: block; font-size: 0.65rem; color: var(--text-light); }
.mock-online { display: inline-flex; align-items: center; gap: 6px; font-size: 0.7rem; font-weight: 600; color: var(--success); }
.online-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--success); animation: pulse 2s infinite; }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }

.mock-body { padding: 10px 12px; display: flex; flex-direction: column; gap: 8px; }
.mock-row { display: flex; align-items: center; gap: 10px; padding: 9px 10px; border-radius: 10px; transition: background var(--transition); }
.mock-row:hover { background: var(--bg); }
.mock-thumb {
  width: 34px; height: 42px; border-radius: 5px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 800; font-size: 0.7rem;
}
.t1 { background: linear-gradient(135deg, #3b82f6, #2563eb); }
.t2 { background: linear-gradient(135deg, #8b5cf6, #7c3aed); }
.t3 { background: linear-gradient(135deg, #f59e0b, #d97706); }
.mock-row-main { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.mock-title { font-size: 0.82rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mock-sub { font-size: 0.68rem; color: var(--text-light); }
.mock-badge { font-size: 0.62rem; font-weight: 700; padding: 3px 8px; border-radius: 20px; white-space: nowrap; }
.mock-badge.avail { background: var(--success-light); color: var(--success); }
.mock-badge.out { background: var(--danger-light); color: var(--danger); }

.mock-card-foot { padding: 10px 14px; border-top: 1px solid var(--border-light); }
.mock-notif {
  display: flex; align-items: center; gap: 8px;
  background: var(--primary-light); color: var(--primary);
  font-size: 0.72rem; font-weight: 600;
  padding: 8px 12px; border-radius: 10px;
}
.notif-icon { font-size: 0.9rem; }

.float-chip {
  position: absolute; display: flex; align-items: center; gap: 10px;
  background: #fff; border-radius: 14px; padding: 10px 14px;
  box-shadow: 0 14px 34px rgba(30, 41, 59, 0.18); border: 1px solid var(--border-light);
  animation: chipFloat 6s ease-in-out infinite;
}
@keyframes chipFloat { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-14px); } }
.chip-1 { top: 40px; right: -10px; animation-delay: 0.5s; }
.chip-2 { bottom: 70px; left: -16px; animation-delay: 1.8s; }
.chip-emoji {
  width: 34px; height: 34px; border-radius: 9px;
  display: flex; align-items: center; justify-content: center; font-size: 1rem;
  background: var(--success-light);
}
.chip-2 .chip-emoji { background: var(--warning-light); }
.chip-text { display: flex; flex-direction: column; }
.chip-text strong { font-size: 0.78rem; }
.chip-text span { font-size: 0.66rem; color: var(--text-light); }

/* ── Sections ────────────────────────── */
.section-container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }
.section-tag {
  display: inline-block; padding: 4px 12px; background: var(--primary-light);
  color: var(--primary); border-radius: 20px; font-size: 0.75rem; font-weight: 600;
  text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 12px;
}
.section-title { font-size: 2rem; font-weight: 800; color: var(--text); margin-bottom: 8px; letter-spacing: -0.01em; }
.section-subtitle { font-size: 1rem; color: var(--text-secondary); margin-bottom: 40px; max-width: 520px; }

/* ── Features ─────────────────────────── */
.features-section { padding: 80px 24px; background: #fff; }
.features-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.feature-card {
  padding: 28px 24px; border-radius: var(--radius-lg);
  border: 1px solid var(--border-light); background: var(--bg-card);
  transition: transform var(--transition), box-shadow var(--transition), border-color var(--transition);
}
.feature-card:hover { transform: translateY(-6px); box-shadow: var(--shadow-lg); border-color: var(--border); }
.feature-icon {
  width: 52px; height: 52px; border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.4rem; margin-bottom: 16px;
}
.feature-title { font-size: 1.05rem; font-weight: 700; margin-bottom: 8px; }
.feature-desc { font-size: 0.88rem; color: var(--text-secondary); line-height: 1.6; }

/* ── How It Works ─────────────────────── */
.how-section { padding: 80px 24px; background: var(--bg); }
.steps-grid { display: flex; align-items: stretch; gap: 20px; }
.step-card {
  flex: 1; padding: 30px 24px; background: var(--bg-card);
  border-radius: var(--radius-lg); border: 1px solid var(--border-light); text-align: center;
  transition: transform var(--transition), box-shadow var(--transition);
}
.step-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-md); }
.step-number {
  width: 46px; height: 46px; border-radius: 50%; background: var(--primary);
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 800; font-size: 1.1rem; margin: 0 auto 14px;
  box-shadow: 0 6px 14px rgba(37, 99, 235, 0.3);
}
.step-title { font-size: 1.05rem; font-weight: 700; margin-bottom: 6px; }
.step-desc { font-size: 0.85rem; color: var(--text-secondary); line-height: 1.55; }
.step-arrow { display: flex; align-items: center; color: var(--text-light); flex-shrink: 0; }

/* ── Stats Bar ────────────────────────── */
.stats-bar-section { padding: 60px 24px; background: linear-gradient(135deg, #1e293b, #0f172a); }
.stats-bar { display: flex; justify-content: space-around; gap: 20px; flex-wrap: wrap; }
.stat-item { text-align: center; color: #fff; flex: 1; min-width: 160px; }
.stat-icon { display: block; font-size: 1.5rem; margin-bottom: 8px; }
.stat-value { display: block; font-size: 1.8rem; font-weight: 800; background: linear-gradient(120deg, #60a5fa, #a78bfa); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.stat-label { display: block; font-size: 0.82rem; color: var(--text-sidebar); margin-top: 4px; }

/* ── CTA ──────────────────────────────── */
.cta-section { padding: 80px 24px; background: #fff; }
.cta-card {
  position: relative; text-align: center; padding: 52px 32px; border-radius: var(--radius-xl);
  background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%); color: #fff;
  overflow: hidden;
}
.cta-card::before {
  content: ''; position: absolute; width: 300px; height: 300px; border-radius: 50%;
  background: rgba(255, 255, 255, 0.12); top: -140px; right: -90px;
}
.cta-card::after {
  content: ''; position: absolute; width: 220px; height: 220px; border-radius: 50%;
  background: rgba(255, 255, 255, 0.08); bottom: -120px; left: -60px;
}
.cta-title { font-size: 2rem; font-weight: 800; margin-bottom: 8px; position: relative; }
.cta-subtitle { font-size: 1rem; opacity: 0.85; margin-bottom: 28px; position: relative; }
.cta-actions { display: flex; gap: 12px; justify-content: center; position: relative; flex-wrap: wrap; }
.cta-actions .btn-primary { background: #fff; color: var(--primary); }
.cta-actions .btn-primary:hover { background: #f0f0f0; box-shadow: 0 8px 24px rgba(0,0,0,0.2); }
.cta-actions .btn-ghost { color: #fff; border: 1px solid rgba(255,255,255,0.4); }
.cta-actions .btn-ghost:hover { background: rgba(255,255,255,0.12); }

/* ── Footer ───────────────────────────── */
.landing-footer { padding: 40px 24px; background: var(--bg); border-top: 1px solid var(--border-light); }
.footer-container { max-width: 1200px; margin: 0 auto; text-align: center; }
.footer-brand { margin-bottom: 16px; }
.footer-logo { font-size: 1.3rem; }
.footer-name { font-size: 1.1rem; font-weight: 800; margin-left: 6px; }
.footer-tagline { font-size: 0.82rem; color: var(--text-light); margin-top: 4px; }
.footer-links { display: flex; justify-content: center; gap: 24px; margin-bottom: 20px; }
.footer-link { font-size: 0.88rem; color: var(--text-secondary); transition: color var(--transition); }
.footer-link:hover { color: var(--primary); }
.footer-bottom { font-size: 0.78rem; color: var(--text-light); }

/* ── Responsive ───────────────────────── */
@media (max-width: 900px) {
  .hero-container { grid-template-columns: 1fr; text-align: center; }
  .hero-subtitle { max-width: 100%; margin-left: auto; margin-right: auto; }
  .hero-actions { justify-content: center; }
  .hero-points { justify-content: center; }
  .hero-visual { display: none; }
  .features-grid { grid-template-columns: repeat(2, 1fr); }
  .steps-grid { flex-direction: column; }
  .step-arrow { transform: rotate(90deg); justify-content: center; }
  .nav-links { display: none; }
}
@media (max-width: 600px) {
  .hero-title { font-size: 2.3rem; }
  .features-grid { grid-template-columns: 1fr; }
  .stats-bar { gap: 28px; }
  .nav-actions .btn-ghost { display: none; }
}
</style>
