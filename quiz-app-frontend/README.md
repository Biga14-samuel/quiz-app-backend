Quiz App Frontend (Vue 3 + Vite)

Overview
Frontend SPA pour l'application Quiz App.
Il consomme l'API Flask (/api) pour:

- authentification JWT
- CRUD des quiz
- passage de quiz via lien public
- affichage des resultats et statistiques

Tech Stack

- Vue 3 (Composition API)
- Vue Router 4
- Pinia
- Axios
- Vue Toastification
- Heroicons
- Vite 5

Structure

- src/main.js: bootstrap app (Pinia, Router, Toast)
- src/App.vue: shell global (header/footer + router view)
- src/router/index.js`: routes + guards auth
- src/services/: appels API (api.js, auth.service.js, quiz.service.js, attempt.service.js)
- src/stores/: etat global (auth.js, quiz.js, attempt.js)
- src/views/: pages (Home, Login, Register, Dashboard, CreateQuiz, QuizDetail, TakeQuiz, Results, 404)
- src/components/common/: composants reutilisables UI
- src/components/quiz/: composants quiz (cards, form, stats, question form)
- src/components/attempt/: composants tentative/resultats
- src/utils/: validateurs, formatters, constantes
- src/assets/styles/`: theme global (variables.css, main.css)

Routes Frontend

- Public:
  - /
  - /login
  - /register
  - /take/:uniqueLink
  - /results/:attemptId
- Protegees (JWT):
  - /dashboard
  - /quiz/create
  - /quiz/:id
  - /quiz/:id/edit

Logique Importante

- Intercepteur Axios:
  - ajoute automatiquement Authorization: Bearer <access_token>
  - tente un refresh token sur 401
  - redirige vers /login si refresh impossible
- Edition quiz:
  - si le quiz a deja des tentatives, l'edition est limitee aux metadonnees
  - les questions/options ne sont plus modifiables

Variables d'environnement
Fichier: quiz-app-frontend/.env.development

env
VITE_API_BASE_URL=http://localhost:5000/api
VITE_APP_NAME=Quiz App

Installation
Depuis quiz-app-frontend:

powershell
npm install

Lancement
Depuis quiz-app-frontend:

powershell
npm run dev

Frontend disponible sur cdhttp://localhost:3000.

Build Production
powershell
npm run build
npm run preview

Flux de donnees

1. Vue (page/composant) appelle une action Pinia.
2. Store appelle un service API.
3. Service utilise l'instance Axios (api.js).
4. La reponse met a jour l'etat du store.
5. L'UI se met a jour automatiquement.

Scripts NPM

- npm run dev: serveur de developpement
- npm run build: build production
- npm run preview: preview du build

Troubleshooting rapide

- Si l'API ne repond pas:
  - verifier que le backend tourne sur http://localhost:5000
  - verifier VITE_API_BASE_URL
- Si redirections login boucle:
  - nettoyer localStorage (access_token, refresh_token, user)
- Si CORS en dev:
  - utiliser le proxy Vite deja configure sur /api
