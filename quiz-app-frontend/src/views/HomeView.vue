<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const authStore = useAuthStore();

const isAuthenticated = computed(() => authStore.isAuthenticated);

function goToDashboard() {
  if (isAuthenticated.value) {
    router.push({ name: "dashboard" });
    return;
  }
  router.push({ name: "register" });
}
</script>

<template>
  <div class="home-page">
    <main class="home-content">
      <section class="hero">
        <div class="container">
          <div class="hero-content">
            <h1 class="hero-title">
              Creez et partagez des quiz
              <span class="highlight">facilement</span>
            </h1>
            <p class="hero-subtitle">
              Une plateforme simple et intuitive pour creer des quiz interactifs et suivre les
              performances de vos participants.
            </p>
            <div class="hero-actions">
              <button class="btn btn-primary btn-lg" type="button" @click="goToDashboard">
                {{ isAuthenticated ? "Mon tableau de bord" : "Commencer gratuitement" }}
              </button>
              <router-link
                v-if="!isAuthenticated"
                :to="{ name: 'login' }"
                class="btn btn-outline btn-lg"
              >
                Se connecter
              </router-link>
            </div>
          </div>
        </div>
      </section>

      <section class="features">
        <div class="container">
          <h2 class="section-title">Fonctionnalites</h2>
          <div class="features-grid">
            <div class="feature-card">
              <div class="feature-icon">Create</div>
              <h3>Creation facile</h3>
              <p>Creez des quiz en quelques clics avec une interface intuitive.</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">Share</div>
              <h3>Partage simple</h3>
              <p>Generez un lien unique et envoyez-le a vos participants.</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">Stats</div>
              <h3>Statistiques detaillees</h3>
              <p>Suivez les performances et analysez les resultats.</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">Fast</div>
              <h3>Resultats instantanes</h3>
              <p>Les participants obtiennent leur score immediatement.</p>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.home-page {
  display: flex;
  flex-direction: column;
  min-height: 100%;
}

.home-content {
  flex: 1;
}

.hero {
  background: linear-gradient(140deg, #0ea5e9 0%, #14b8a6 60%, #22c55e 100%);
  color: #fff;
  padding: 5.5rem 0;
  text-align: center;
  border-radius: var(--border-radius);
}

.hero-content {
  max-width: 820px;
  margin: 0 auto;
}

.hero-title {
  font-size: clamp(2.2rem, 5.5vw, 3.6rem);
  font-weight: 800;
  margin-bottom: 1.2rem;
  line-height: 1.1;
}

.highlight {
  display: block;
  background: linear-gradient(135deg, #fde047, #f97316);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-subtitle {
  font-size: 1.15rem;
  margin-bottom: 2rem;
  opacity: 0.95;
  line-height: 1.6;
}

.hero-actions {
  display: flex;
  gap: 0.8rem;
  justify-content: center;
  flex-wrap: wrap;
}

.btn-lg {
  padding: 0.95rem 1.9rem;
  font-size: 1.08rem;
}

.features {
  padding: 4rem 0;
  background-color: var(--bg-secondary);
}

.section-title {
  text-align: center;
  font-size: 2.2rem;
  font-weight: 700;
  margin-bottom: 2.4rem;
  color: var(--text-primary);
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1.5rem;
}

.feature-card {
  background: var(--bg-primary);
  padding: 1.8rem;
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-md);
  text-align: center;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}

.feature-icon {
  width: fit-content;
  margin: 0 auto 0.9rem;
  font-weight: 700;
  color: var(--primary-color);
}

.feature-card h3 {
  font-size: 1.3rem;
  margin-bottom: 0.65rem;
  color: var(--text-primary);
}

.feature-card p {
  color: var(--text-secondary);
  line-height: 1.5;
}
</style>
