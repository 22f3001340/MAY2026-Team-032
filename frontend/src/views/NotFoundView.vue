<template>
  <div class="not-found">
    <div class="not-found-content">
      <h1 class="not-found-code">404</h1>
      <p class="not-found-text">Page not found</p>
      <p class="not-found-sub">The page you're looking for doesn't exist.</p>
      <router-link to="/" class="btn btn-primary">Go Home</router-link>
    </div>
  </div>
</template>

<style scoped>
.not-found {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  background: var(--bg);
}
.not-found-code {
  font-size: 6rem;
  font-weight: 800;
  color: var(--border);
  line-height: 1;
}
.not-found-text {
  font-size: 1.5rem;
  font-weight: 600;
  margin-top: 8px;
}
.not-found-sub {
  color: var(--text-secondary);
  margin-top: 8px;
  margin-bottom: 24px;
}
</style>
