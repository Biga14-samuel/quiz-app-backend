from flask import request
from flask_jwt_extended import jwt_required

from app import db
from app.models import Option, Question, Quiz
from app.routers import quiz_bp
from app.utils import error_response, get_current_user, success_response


@quiz_bp.route("", methods=["POST"])
@jwt_required()
def create_quiz():
    """
    Create a new quiz with questions and options.

    Body JSON:
    {
        "title": "Mon Quiz Python",
        "description": "Un quiz pour tester vos connaissances",
        "time_limit": 30,
        "questions": [
            {
                "text": "Quelle est la capitale de la France ?",
                "points": 5,
                "options": [
                    {"text": "Paris", "is_correct": true},
                    {"text": "Lyon", "is_correct": false}
                ]
            }
        ]
    }
    """
    try:
        current_user = get_current_user()
        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        data = request.get_json(silent=True) or {}
        if not data:
            return error_response("Aucune donnee fournie", 400)

        title = (data.get("title") or "").strip()
        description = (data.get("description") or "").strip()
        time_limit = data.get("time_limit")
        questions_data = data.get("questions") or []

        if not isinstance(questions_data, list):
            return error_response("Le champ questions doit etre une liste", 400)

        if not title:
            return error_response("Le titre est requis", 400)

        if len(title) < 3:
            return error_response("Le titre doit contenir au moins 3 caracteres", 400)

        if not questions_data:
            return error_response("Au moins une question est requise", 400)

        if time_limit is not None:
            try:
                time_limit = int(time_limit)
            except (TypeError, ValueError):
                return error_response("time_limit doit etre un entier", 400)

            if time_limit <= 0:
                return error_response("time_limit doit etre superieur a 0", 400)

        quiz = Quiz(
            title=title,
            description=description or None,
            time_limit=time_limit,
            creator_id=current_user.id,
        )
        db.session.add(quiz)
        db.session.flush()

        for index, question_data in enumerate(questions_data):
            if not isinstance(question_data, dict):
                db.session.rollback()
                return error_response(
                    f"La question {index + 1} est invalide", 400
                )

            question_text = (question_data.get("text") or "").strip()
            points = question_data.get("points", 1)
            options_data = question_data.get("options") or []

            if not isinstance(options_data, list):
                db.session.rollback()
                return error_response(
                    f"Les options de la question {index + 1} doivent etre une liste",
                    400,
                )

            if not question_text:
                db.session.rollback()
                return error_response(
                    f"Le texte de la question {index + 1} est requis", 400
                )

            try:
                points = int(points)
            except (TypeError, ValueError):
                db.session.rollback()
                return error_response(
                    f"Les points de la question {index + 1} doivent etre un entier",
                    400,
                )

            if points <= 0:
                db.session.rollback()
                return error_response(
                    f"Les points de la question {index + 1} doivent etre superieurs a 0",
                    400,
                )

            if len(options_data) < 2:
                db.session.rollback()
                return error_response(
                    f"La question {index + 1} doit avoir au moins 2 options", 400
                )

            has_correct = any(bool(opt.get("is_correct", False)) for opt in options_data)
            if not has_correct:
                db.session.rollback()
                return error_response(
                    f"La question {index + 1} doit avoir au moins une bonne reponse",
                    400,
                )

            question = Question(
                text=question_text,
                order=index + 1,
                points=points,
                quiz_id=quiz.id,
            )
            db.session.add(question)
            db.session.flush()

            for opt_index, option_data in enumerate(options_data):
                option_text = (option_data.get("text") or "").strip()
                is_correct = bool(option_data.get("is_correct", False))

                if not option_text:
                    db.session.rollback()
                    return error_response("Le texte de l'option est requis", 400)

                option = Option(
                    text=option_text,
                    is_correct=is_correct,
                    order=opt_index + 1,
                    question_id=question.id,
                )
                db.session.add(option)

        db.session.commit()

        return success_response(
            data={"quiz": quiz.to_dict(include_questions=True)},
            message="Quiz cree avec succes",
            status=201,
        )

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@quiz_bp.route("", methods=["GET"])
@jwt_required()
def get_my_quizzes():
    """
    Fetch the quizzes created by the current user (paginated).

    Query params:
        page: page number (default: 1)
        per_page: page size (default: 10)
    """
    try:
        current_user = get_current_user()
        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)

        if page < 1:
            page = 1
        if per_page < 1:
            per_page = 10
        per_page = min(per_page, 100)

        pagination = (
            Quiz.query.filter_by(creator_id=current_user.id)
            .order_by(Quiz.created_at.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        quizzes = [quiz.to_dict() for quiz in pagination.items]

        return success_response(
            data={
                "quizzes": quizzes,
                "pagination": {
                    "page": page,
                    "per_page": per_page,
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "has_next": pagination.has_next,
                    "has_prev": pagination.has_prev,
                },
            }
        )

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@quiz_bp.route("/<int:quiz_id>", methods=["GET"])
@jwt_required()
def get_quiz(quiz_id):
    """Fetch a single quiz (creator only)."""
    try:
        current_user = get_current_user()
        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        quiz = Quiz.query.get(quiz_id)

        if not quiz:
            return error_response("Quiz non trouve", 404)

        if quiz.creator_id != current_user.id:
            return error_response("Acces non autorise", 403)

        return success_response(data={"quiz": quiz.to_dict(include_questions=True)})

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@quiz_bp.route("/<int:quiz_id>", methods=["PUT"])
@jwt_required()
def update_quiz(quiz_id):
    """
    Update a quiz, including optional full questions/options update.

    Body JSON supports:
    {
        "title": "Nouveau titre",
        "description": "Nouvelle description",
        "is_active": true,
        "time_limit": 45,
        "questions": [
            {
                "id": 1,  // optional for existing question
                "text": "Question ?",
                "points": 5,
                "options": [
                    {"id": 10, "text": "Option A", "is_correct": false},
                    {"id": 11, "text": "Option B", "is_correct": true}
                ]
            }
        ]
    }
    """
    try:
        current_user = get_current_user()
        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        quiz = Quiz.query.get(quiz_id)

        if not quiz:
            return error_response("Quiz non trouve", 404)

        if quiz.creator_id != current_user.id:
            return error_response("Acces non autorise", 403)

        data = request.get_json(silent=True) or {}
        if not data:
            return error_response("Aucune donnee fournie", 400)

        if "title" in data:
            title = (data.get("title") or "").strip()
            if not title or len(title) < 3:
                return error_response(
                    "Le titre doit contenir au moins 3 caracteres", 400
                )
            quiz.title = title

        if "description" in data:
            quiz.description = (data.get("description") or "").strip()

        if "is_active" in data:
            is_active = data.get("is_active")
            if not isinstance(is_active, bool):
                return error_response("is_active doit etre un booleen", 400)
            quiz.is_active = is_active

        if "time_limit" in data:
            time_limit = data.get("time_limit")
            if time_limit is None:
                quiz.time_limit = None
            else:
                try:
                    time_limit = int(time_limit)
                except (TypeError, ValueError):
                    return error_response("time_limit doit etre un entier", 400)

                if time_limit <= 0:
                    return error_response("time_limit doit etre superieur a 0", 400)

                quiz.time_limit = time_limit

        if "questions" in data:
            questions_data = data.get("questions")

            if not isinstance(questions_data, list) or len(questions_data) == 0:
                return error_response("Au moins une question est requise", 400)

            validated_questions = []
            seen_question_ids = set()

            for q_index, question_data in enumerate(questions_data):
                if not isinstance(question_data, dict):
                    return error_response(
                        f"La question {q_index + 1} est invalide", 400
                    )

                question_id = question_data.get("id")
                if question_id is not None:
                    try:
                        question_id = int(question_id)
                    except (TypeError, ValueError):
                        return error_response(
                            f"L'ID de la question {q_index + 1} est invalide", 400
                        )
                    if question_id in seen_question_ids:
                        return error_response(
                            f"La question {q_index + 1} est dupliquee", 400
                        )
                    seen_question_ids.add(question_id)

                question_text = (question_data.get("text") or "").strip()
                if not question_text:
                    return error_response(
                        f"Le texte de la question {q_index + 1} est requis", 400
                    )

                points = question_data.get("points", 1)
                try:
                    points = int(points)
                except (TypeError, ValueError):
                    return error_response(
                        f"Les points de la question {q_index + 1} doivent etre un entier",
                        400,
                    )

                if points <= 0:
                    return error_response(
                        f"Les points de la question {q_index + 1} doivent etre superieurs a 0",
                        400,
                    )

                options_data = question_data.get("options")
                if not isinstance(options_data, list) or len(options_data) < 2:
                    return error_response(
                        f"La question {q_index + 1} doit avoir au moins 2 options", 400
                    )

                validated_options = []
                seen_option_ids = set()
                has_correct = False

                for o_index, option_data in enumerate(options_data):
                    if not isinstance(option_data, dict):
                        return error_response(
                            f"L'option {o_index + 1} de la question {q_index + 1} est invalide",
                            400,
                        )

                    option_id = option_data.get("id")
                    if option_id is not None:
                        try:
                            option_id = int(option_id)
                        except (TypeError, ValueError):
                            return error_response(
                                f"L'ID de l'option {o_index + 1} de la question {q_index + 1} est invalide",
                                400,
                            )
                        if option_id in seen_option_ids:
                            return error_response(
                                f"L'option {o_index + 1} de la question {q_index + 1} est dupliquee",
                                400,
                            )
                        seen_option_ids.add(option_id)

                    option_text = (option_data.get("text") or "").strip()
                    if not option_text:
                        return error_response(
                            f"Le texte de l'option {o_index + 1} de la question {q_index + 1} est requis",
                            400,
                        )

                    is_correct = bool(option_data.get("is_correct", False))
                    if is_correct:
                        has_correct = True

                    validated_options.append(
                        {
                            "id": option_id,
                            "text": option_text,
                            "is_correct": is_correct,
                        }
                    )

                if not has_correct:
                    return error_response(
                        f"La question {q_index + 1} doit avoir au moins une bonne reponse",
                        400,
                    )

                validated_questions.append(
                    {
                        "id": question_id,
                        "text": question_text,
                        "points": points,
                        "options": validated_options,
                    }
                )

            existing_questions = {q.id: q for q in quiz.questions.all()}
            has_attempts = quiz.attempts.count() > 0

            if has_attempts:
                return error_response(
                    "Impossible de modifier les questions/options: ce quiz a deja des tentatives",
                    400,
                )

            incoming_question_ids = {
                q["id"] for q in validated_questions if q["id"] is not None
            }
            removed_question_ids = set(existing_questions.keys()) - incoming_question_ids

            for removed_question_id in removed_question_ids:
                db.session.delete(existing_questions[removed_question_id])

            for q_index, question_data in enumerate(validated_questions):
                question_id = question_data["id"]

                if question_id is not None:
                    if question_id not in existing_questions:
                        return error_response(
                            f"La question {q_index + 1} n'appartient pas a ce quiz",
                            400,
                        )
                    question = existing_questions[question_id]
                    existing_options = {opt.id: opt for opt in question.options.all()}
                else:
                    question = Question(quiz_id=quiz.id)
                    db.session.add(question)
                    existing_options = {}

                question.text = question_data["text"]
                question.points = question_data["points"]
                question.order = q_index + 1

                incoming_option_ids = {
                    opt["id"] for opt in question_data["options"] if opt["id"] is not None
                }
                removed_option_ids = set(existing_options.keys()) - incoming_option_ids

                for removed_option_id in removed_option_ids:
                    db.session.delete(existing_options[removed_option_id])

                for o_index, option_data in enumerate(question_data["options"]):
                    option_id = option_data["id"]

                    if option_id is not None:
                        if option_id not in existing_options:
                            return error_response(
                                f"L'option {o_index + 1} de la question {q_index + 1} n'appartient pas a cette question",
                                400,
                            )
                        option = existing_options[option_id]
                    else:
                        option = Option(question=question)
                        db.session.add(option)

                    option.text = option_data["text"]
                    option.is_correct = option_data["is_correct"]
                    option.order = o_index + 1

        db.session.commit()

        return success_response(
            data={"quiz": quiz.to_dict(include_questions=True)},
            message="Quiz mis a jour",
        )

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@quiz_bp.route("/<int:quiz_id>", methods=["DELETE"])
@jwt_required()
def delete_quiz(quiz_id):
    """Delete a quiz and its related data."""
    try:
        current_user = get_current_user()
        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        quiz = Quiz.query.get(quiz_id)

        if not quiz:
            return error_response("Quiz non trouve", 404)

        if quiz.creator_id != current_user.id:
            return error_response("Acces non autorise", 403)

        db.session.delete(quiz)
        db.session.commit()

        return success_response(message="Quiz supprime avec succes")

    except Exception as exc:
        db.session.rollback()
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@quiz_bp.route("/public/<string:unique_link>", methods=["GET"])
def get_quiz_by_link(unique_link):
    """Fetch a quiz by its unique share link (public)."""
    try:
        quiz = Quiz.query.filter_by(unique_link=unique_link).first()

        if not quiz:
            return error_response("Quiz non trouve", 404)

        if not quiz.is_active:
            return error_response("Ce quiz n'est plus actif", 403)

        quiz_data = quiz.to_dict(include_questions=True)

        # Ensure correct answers are not exposed.
        if "questions" in quiz_data:
            for question in quiz_data["questions"]:
                if "options" in question:
                    for option in question["options"]:
                        option.pop("is_correct", None)

        return success_response(data={"quiz": quiz_data})

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)


@quiz_bp.route("/<int:quiz_id>/stats", methods=["GET"])
@jwt_required()
def get_quiz_stats(quiz_id):
    """Fetch quiz statistics for the creator."""
    try:
        current_user = get_current_user()
        if not current_user:
            return error_response("Utilisateur non trouve", 404)

        quiz = Quiz.query.get(quiz_id)

        if not quiz:
            return error_response("Quiz non trouve", 404)

        if quiz.creator_id != current_user.id:
            return error_response("Acces non autorise", 403)

        completed_attempts = quiz.attempts.filter_by(is_completed=True).all()

        if not completed_attempts:
            return success_response(
                data={
                    "total_attempts": 0,
                    "average_score": 0,
                    "attempts": [],
                }
            )

        scores = [attempt.score for attempt in completed_attempts if attempt.score is not None]
        average_score = sum(scores) / len(scores) if scores else 0

        return success_response(
            data={
                "total_attempts": len(completed_attempts),
                "average_score": round(average_score, 2),
                "highest_score": max(scores) if scores else 0,
                "lowest_score": min(scores) if scores else 0,
                "attempts": [attempt.to_dict() for attempt in completed_attempts],
            }
        )

    except Exception as exc:
        return error_response(f"Erreur serveur: {str(exc)}", 500)
