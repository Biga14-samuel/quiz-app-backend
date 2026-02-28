<template>
  <footer class="app-footer">
    <div class="container">
      <div class="footer-content">
        <p>&copy; 2026 Quiz App. Tous droits reserves.</p>
        <div class="footer-links">
          <a href="#" class="footer-link">A propos</a>
          <a href="#" class="footer-link">Contact</a>
          <a href="#" class="footer-link">Conditions d'utilisation</a>
        </div>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.app-footer {
  background: var(--bg-primary);
  border-top: 1px solid var(--border-color);
  margin-top: auto;
  padding: 1.5rem 0;
}

.footer-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  color: var(--text-secondary);
}

.footer-links {
  display: flex;
  gap: 1.3rem;
}

.footer-link {
  color: var(--text-secondary);
  text-decoration: none;
  transition: color 0.2s ease;
}

.footer-link:hover {
  color: var(--primary-color);
}

@media (max-width: 768px) {
  .footer-content {
    flex-direction: column;
    text-align: center;
  }
}
</style>
