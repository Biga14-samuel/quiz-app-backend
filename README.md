Quiz App Backend (Flask)

Overview
API REST pour creer des quiz, gerer des questions et permettre aux participants de repondre avec un systeme de score. L'authentification est geree par JWT. Les quiz peuvent etre partages via un lien unique public.

Fonctionnalites

- Authentification JWT (inscription, connexion, refresh, profil, changement de mot de passe)
- CRUD complet des quiz (create, read, update, delete)
- Questions + options de reponse par quiz
- Lien public unique pour passer un quiz
- Tentatives et reponses des participants
- Statistiques par quiz

Tech Stack

- Flask 3
- Flask-SQLAlchemy
- Flask-Migrate (Alembic)
- Flask-JWT-Extended
- Flask-CORS

Structure du projet

- app/**init**.py : factory Flask + extensions + blueprints
- app/models.py : modeles SQLAlchemy
- app/utils.py : validations + reponses standardisees
- app/routers/auth.py : routes d'authentification
- `app/routers/quiz.py : routes CRUD quiz
- app/routers/response.py : routes tentatives/reponses
- run.py : point d'entree principal
- migrations/ : migrations Alembic

Installation

1. Creer et activer un venv
   powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2. Installer les dependances
   powershell
   & ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt

3. Configurer les variables d'environnement
   Editez `.env` a la racine. Exemple :

FLASK_APP=run.py
SECRET_KEY=change-me
JWT_SECRET_KEY=change-me
DATABASE_URI=sqlite:///quiz.db

4. Initialiser la base et lancer les migrations

powershell
& ".\.venv\Scripts\python.exe" -m flask --app run.py db init
& ".\.venv\Scripts\python.exe" -m flask --app run.py db migrate -m "Initial"
& ".\.venv\Scripts\python.exe" -m flask --app run.py db upgrade

5. Lancer l'API

powershell
& ".\.venv\Scripts\python.exe" -m flask --app run.py run

Base de donnees

- Par defaut, SQLite est utilise.
- Le fichier est cree dans `instance/quiz.db`.
- Pour une autre base, changez DATABASE_URI.

Authentification JWT

- Envoyez le token dans le header : Authorization: Bearer <token>.

Routes Auth

- POST /api/auth/register
- POST /api/auth/login
- POST /api/auth/refresh
- GET /api/auth/me
- PUT /api/auth/profile
- POST /api/auth/change-password
- POST /api/auth/logout

Routes Quiz (JWT requis)

- POST /api/quizzes
- GET /api/quizzes
- GET /api/quizzes/<id>
- PUT /api/quizzes/<id
- DELETE /api/quizzes/<id>
- GET /api/quizzes/<id>/stats

Routes Quiz public

- GET /api/quizzes/public/<unique_link>

Routes Reponses (public)

- POST /api/responses/start
- POST /api/responses/submit
- GET /api/responses/<attempt_id>/results`

Exemple rapide (cURL)

bash
curl -X POST http://localhost:5000/api/auth/register \
 -H "Content-Type: application/json" \
 -d '{"username":"test","email":"test@example.com","password":"password123"}'

Notes

- Les reponses correctes ne sont jamais exposees sur les routes publiques.
- Le calcul du score prend en compte toutes les questions du quiz.
