from datetime import datetime

from flask import request

from app import db
from app.models import Answer, Option, Question, Quiz, QuizAttempt
from app.routers import response_bp
from app.utils import error_response, success_response


@response_bp.route("/start", methods=["POST"])
def start_quiz_attempt():
    """
    Start a new quiz attempt.

    Body JSON:
    {
        "unique_link": "uuid-du-quiz",
        "participant_name": "John Doe"
    }
    """
    try:
        data = request.get_json(silent=True) or {}

        if not data:
            return error_response("Aucune donnee fournie", 400)

        unique_link = (data.get("unique_link") or "").strip()
        participant_name = (data.get("participant_name") or "").strip()

        if not unique_link:
            return error_response("Le lien du quiz est requis", 400)

        quiz = Quiz.query.filter_by(unique_link=unique_link).first()

        if not quiz:
            return error_response("Quiz non trouve", 404)

        if not quiz.is_active:
            return error_response("Ce quiz n'est plus actif", 403)

        attempt = QuizAttempt(
            quiz_id=quiz.id,
            participant_name=participant_name or "Anonyme",
        )
        db.session.add(attempt)
        db.session.commit()

        quiz_data = quiz.to_dict(include_questions=True)

        # Ensure correct answers are not exposed.
        if "questions" in quiz_data:
            for question in quiz_data["questions"]:
                if "options" in question:
                    for option in question["options"]:
                        option.pop("is_correct", None)

        return success_response(
            data={
                "attempt_id": attempt.id,
                "quiz": quiz_data,
            },
            message="Tentative demarree",
            status=201,
        )

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@response_bp.route("/submit", methods=["POST"])
def submit_answers():
    """
    Submit quiz answers for an attempt.

    Body JSON:
    {
        "attempt_id": 1,
        "answers": [
            {"question_id": 1, "option_id": 3}
        ]
    }
    """
    try:
        data = request.get_json(silent=True) or {}

        if not data:
            return error_response("Aucune donnee fournie", 400)

        attempt_id = data.get("attempt_id")
        answers_data = data.get("answers") or []

        if not attempt_id:
            return error_response("L'ID de la tentative est requis", 400)

        if not isinstance(answers_data, list) or not answers_data:
            return error_response("La liste des reponses est requise", 400)

        attempt = QuizAttempt.query.get(attempt_id)

        if not attempt:
            return error_response("Tentative non trouvee", 404)

        if attempt.is_completed:
            return error_response("Cette tentative a deja ete soumise", 400)

        for answer_data in answers_data:
            if not isinstance(answer_data, dict):
                continue

            question_id = answer_data.get("question_id")
            option_id = answer_data.get("option_id")

            if not question_id or not option_id:
                continue

            question = Question.query.filter_by(
                id=question_id,
                quiz_id=attempt.quiz_id,
            ).first()

            if not question:
                continue

            option = Option.query.filter_by(
                id=option_id,
                question_id=question_id,
            ).first()

            if not option:
                continue

            existing = Answer.query.filter_by(
                attempt_id=attempt.id,
                question_id=question_id,
            ).first()

            if existing:
                existing.option_id = option_id
                existing.answered_at = datetime.utcnow()
            else:
                answer = Answer(
                    attempt_id=attempt.id,
                    question_id=question_id,
                    option_id=option_id,
                )
                db.session.add(answer)

        attempt.is_completed = True
        attempt.completed_at = datetime.utcnow()

        score = attempt.calculate_score()

        db.session.commit()

        return success_response(
            data={
                "attempt": attempt.to_dict(include_answers=True),
                "score": score,
            },
            message="Reponses soumises avec succes",
        )

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@response_bp.route("/<int:attempt_id>/results", methods=["GET"])
def get_attempt_results(attempt_id):
    """Fetch detailed results for a completed attempt."""
    try:
        attempt = QuizAttempt.query.get(attempt_id)

        if not attempt:
            return error_response("Tentative non trouvee", 404)

        if not attempt.is_completed:
            return error_response("Cette tentative n'est pas encore terminee", 400)

        results = {
            "attempt": attempt.to_dict(),
            "score": attempt.score,
            "total_questions": attempt.quiz.questions.count(),
            "questions": [],
        }

        for question in attempt.quiz.questions.all():
            user_answer = Answer.query.filter_by(
                attempt_id=attempt.id,
                question_id=question.id,
            ).first()

            correct_option = Option.query.filter_by(
                question_id=question.id,
                is_correct=True,
            ).first()

            question_result = {
                "question": question.to_dict(
                    include_options=True,
                    include_correct_answer=True,
                ),
                "user_answer": user_answer.to_dict(include_correct_answer=True)
                if user_answer
                else None,
                "correct_answer_id": correct_option.id if correct_option else None,
                "is_correct": user_answer.selected_option.is_correct
                if user_answer and user_answer.selected_option
                else False,
            }

            results["questions"].append(question_result)

        return success_response(data=results)

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)
