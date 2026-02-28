from dotenv import load_dotenv

from app import create_app, db
from app.models import User, Quiz, Question, Option, QuizAttempt, Answer

load_dotenv()

app = create_app()

@app.shell_context_processor
def make_shell_context():
    """Rend les modèles disponibles dans le shell Flask"""
    return {
        'db': db,
        'User': User,
        'Quiz': Quiz,
        'Question': Question,
        'Option': Option,
        'QuizAttempt': QuizAttempt,
        'Answer': Answer
    }

if __name__ == '__main__':
    app.run(debug=True)
