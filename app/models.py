from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
import uuid

# ============================================
# Modèle User (Utilisateur)
# ============================================

class User(db.Model):
    """Modèle pour les utilisateurs de l'application"""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    quizzes = db.relationship('Quiz', backref='creator', lazy='dynamic', 
                             cascade='all, delete-orphan')
    attempts = db.relationship('QuizAttempt', backref='user', lazy='dynamic',
                              cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash le mot de passe avant de le stocker"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Vérifie si le mot de passe est correct"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'quiz_count': self.quizzes.count()
        }
    
    def __repr__(self):
        return f'<User {self.username}>'


# ============================================
# Modèle Quiz
# ============================================

class Quiz(db.Model):
    """Modèle pour les quiz"""
    
    __tablename__ = 'quizzes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    unique_link = db.Column(db.String(36), unique=True, nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True)
    time_limit = db.Column(db.Integer)  # en minutes, NULL = pas de limite
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, 
                          onupdate=datetime.utcnow)
    
    # Clé étrangère
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relations
    questions = db.relationship('Question', backref='quiz', lazy='dynamic',
                               cascade='all, delete-orphan', 
                               order_by='Question.order')
    attempts = db.relationship('QuizAttempt', backref='quiz', lazy='dynamic',
                              cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super(Quiz, self).__init__(**kwargs)
        # Générer un lien unique à la création
        if not self.unique_link:
            self.unique_link = str(uuid.uuid4())
    
    def to_dict(self, include_questions=False):
        """Convertit le quiz en dictionnaire"""
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'unique_link': self.unique_link,
            'is_active': self.is_active,
            'time_limit': self.time_limit,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'creator': {
                'id': self.creator.id,
                'username': self.creator.username
            },
            'question_count': self.questions.count(),
            'attempt_count': self.attempts.count()
        }
        
        if include_questions:
            data['questions'] = [q.to_dict(include_options=True) 
                                for q in self.questions.all()]
        
        return data
    
    def __repr__(self):
        return f'<Quiz {self.title}>'


# ============================================
# Modèle Question
# ============================================

class Question(db.Model):
    """Modèle pour les questions d'un quiz"""
    
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    order = db.Column(db.Integer, nullable=False)  # Ordre d'affichage
    points = db.Column(db.Integer, default=1)  # Points pour cette question
    
    # Clé étrangère
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    
    # Relations
    options = db.relationship('Option', backref='question', lazy='dynamic',
                            cascade='all, delete-orphan', 
                            order_by='Option.order')
    answers = db.relationship('Answer', backref='question', lazy='dynamic',
                            cascade='all, delete-orphan')
    
    def to_dict(self, include_options=False, include_correct_answer=False):
        """Convertit la question en dictionnaire"""
        data = {
            'id': self.id,
            'text': self.text,
            'order': self.order,
            'points': self.points
        }
        
        if include_options:
            data['options'] = [opt.to_dict(include_is_correct=include_correct_answer) 
                              for opt in self.options.all()]
        
        return data
    
    def __repr__(self):
        return f'<Question {self.id}: {self.text[:50]}...>'


# ============================================
# Modèle Option (Choix de réponse)
# ============================================

class Option(db.Model):
    """Modèle pour les options de réponse à une question"""
    
    __tablename__ = 'options'
    
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(500), nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    order = db.Column(db.Integer, nullable=False)
    
    # Clé étrangère
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), 
                           nullable=False)
    
    # Relations
    answers = db.relationship('Answer', backref='selected_option', lazy='dynamic')
    
    def to_dict(self, include_is_correct=False):
        """Convertit l'option en dictionnaire"""
        data = {
            'id': self.id,
            'text': self.text,
            'order': self.order
        }
        
        # Ne pas révéler la bonne réponse sauf si demandé
        if include_is_correct:
            data['is_correct'] = self.is_correct
        
        return data
    
    def __repr__(self):
        return f'<Option {self.id}: {self.text[:30]}...>'


# ============================================
# Modèle QuizAttempt (Tentative de quiz)
# ============================================

class QuizAttempt(db.Model):
    """Modèle pour les tentatives de quiz par les utilisateurs"""
    
    __tablename__ = 'quiz_attempts'
    
    id = db.Column(db.Integer, primary_key=True)
    score = db.Column(db.Float)  # Score final
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    is_completed = db.Column(db.Boolean, default=False)
    
    # Participant (peut être anonyme ou connecté)
    participant_name = db.Column(db.String(100))  # Pour les anonymes
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))  # Pour les connectés
    
    # Clé étrangère
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    
    # Relations
    answers = db.relationship('Answer', backref='attempt', lazy='dynamic',
                            cascade='all, delete-orphan')
    
    def calculate_score(self):
        """Calcule le score total de la tentative"""
        total_points = 0
        earned_points = 0

        answers_by_question = {ans.question_id: ans for ans in self.answers.all()}

        for question in self.quiz.questions.all():
            total_points += question.points
            answer = answers_by_question.get(question.id)
            if answer and answer.selected_option and answer.selected_option.is_correct:
                earned_points += question.points
        
        if total_points > 0:
            self.score = (earned_points / total_points) * 100
        else:
            self.score = 0
        
        return self.score
    
    def to_dict(self, include_answers=False):
        """Convertit la tentative en dictionnaire"""
        data = {
            'id': self.id,
            'quiz_id': self.quiz_id,
            'quiz_title': self.quiz.title,
            'score': self.score,
            'started_at': self.started_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'is_completed': self.is_completed,
            'participant_name': self.participant_name
        }
        
        if include_answers:
            data['answers'] = [ans.to_dict() for ans in self.answers.all()]
        
        return data
    
    def __repr__(self):
        return f'<QuizAttempt {self.id} - Quiz {self.quiz_id}>'


# ============================================
# Modèle Answer (Réponse donnée)
# ============================================

class Answer(db.Model):
    """Modèle pour les réponses données lors d'une tentative"""
    
    __tablename__ = 'answers'
    
    id = db.Column(db.Integer, primary_key=True)
    answered_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Clés étrangères
    attempt_id = db.Column(db.Integer, db.ForeignKey('quiz_attempts.id'), 
                          nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), 
                           nullable=False)
    option_id = db.Column(db.Integer, db.ForeignKey('options.id'))
    
    def to_dict(self, include_correct_answer=False):
        """Convertit la réponse en dictionnaire"""
        data = {
            'id': self.id,
            'question_id': self.question_id,
            'question_text': self.question.text,
            'selected_option_id': self.option_id,
            'answered_at': self.answered_at.isoformat()
        }
        
        if include_correct_answer and self.selected_option:
            data['is_correct'] = self.selected_option.is_correct
            data['points_earned'] = self.question.points if self.selected_option.is_correct else 0
        
        return data
    
    def __repr__(self):
        return f'<Answer {self.id} - Question {self.question_id}>'
