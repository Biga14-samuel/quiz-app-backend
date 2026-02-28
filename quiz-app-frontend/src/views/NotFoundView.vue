<script setup>
import { useRouter } from "vue-router";

const router = useRouter();

function goHome() {
  router.push({ name: "home" });
}
</script>

<template>
  <div class="not-found-page">
    <main class="not-found-content">
      <div class="container">
        <div class="not-found-card">
          <h1 class="error-code">404</h1>
          <h2 class="error-title">Page non trouvee</h2>
          <p class="error-message">
            La page que vous recherchez n'existe pas ou a ete deplacee.
          </p>
          <button class="btn btn-primary btn-lg" type="button" @click="goHome">
            Retour a l'accueil
          </button>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.not-found-page {
  min-height: calc(100vh - 170px);
  display: flex;
  flex-direction: column;
}

.not-found-content {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 3.5rem 0;
}

.not-found-card {
  text-align: center;
  max-width: 620px;
}

.error-code {
  font-size: clamp(5rem, 16vw, 8rem);
  font-weight: 800;
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 0.7rem;
}

.error-title {
  font-size: 2rem;
  color: var(--text-primary);
  margin-bottom: 0.8rem;
}

.error-message {
  font-size: 1.1rem;
  color: var(--text-secondary);
  margin-bottom: 1.6rem;
}

.btn-lg {
  padding: 0.95rem 1.7rem;
  font-size: 1.05rem;
}
</style>
