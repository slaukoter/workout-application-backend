from flask import Flask, request, jsonify, make_response
from flask_migrate import Migrate
from sqlalchemy.exc import IntegrityError

from models import db, Workout, Exercise, WorkoutExercise
from schemas import WorkoutSchema, ExerciseSchema, WorkoutExerciseSchema

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
migrate = Migrate(app, db)


workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
workout_ex_schema = WorkoutExerciseSchema()


def error(message, status=400, details=None):
    payload = {"error": message}
    if details is not None:
        payload["details"] = details
    return make_response(jsonify(payload), status)


@app.errorhandler(404)
def not_found(_):
    return error("Not found", 404)


@app.errorhandler(IntegrityError)
def handle_integrity(e):
    db.session.rollback()
    return error("Database constraint failed", 400, str(e.orig))


@app.errorhandler(ValueError)
def handle_value(e):
    db.session.rollback()
    return error("Validation error", 400, str(e))


@app.route("/workouts", methods=["GET"])
def list_workouts():
    workouts = Workout.query.order_by(Workout.date.desc()).all()
    return make_response(jsonify(workouts_schema.dump(workouts)), 200)


@app.route("/workouts/<int:id>", methods=["GET"])
def show_workout(id):
    workout = Workout.query.get(id)
    if not workout:
        return error("Workout not found", 404)
    return make_response(jsonify(workout_schema.dump(workout)), 200)


@app.route("/workouts", methods=["POST"])
def create_workout():
    data = request.get_json() or {}
    try:
        loaded = workout_schema.load(data)
    except Exception as e:
        return error("Schema validation failed", 400, str(e))

    workout = Workout(**loaded)
    db.session.add(workout)
    db.session.commit()
    return make_response(jsonify(workout_schema.dump(workout)), 201)


@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    workout = Workout.query.get(id)
    if not workout:
        return error("Workout not found", 404)

    db.session.delete(workout)
    db.session.commit()
    return make_response(jsonify({"message": "Workout deleted"}), 200)


@app.route("/exercises", methods=["GET"])
def list_exercises():
    exercises = Exercise.query.order_by(Exercise.name.asc()).all()
    return make_response(jsonify(exercises_schema.dump(exercises)), 200)


@app.route("/exercises/<int:id>", methods=["GET"])
def show_exercise(id):
    ex = Exercise.query.get(id)
    if not ex:
        return error("Exercise not found", 404)

    payload = exercise_schema.dump(ex)
    payload["workouts"] = [
        {"id": w.id, "date": w.date.isoformat(), "duration_minutes": w.duration_minutes}
        for w in ex.workouts
    ]
    return make_response(jsonify(payload), 200)


@app.route("/exercises", methods=["POST"])
def create_exercise():
    data = request.get_json() or {}
    try:
        loaded = exercise_schema.load(data)
    except Exception as e:
        return error("Schema validation failed", 400, str(e))

    ex = Exercise(**loaded)
    db.session.add(ex)
    db.session.commit()
    return make_response(jsonify(exercise_schema.dump(ex)), 201)


@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercise(id):
    ex = Exercise.query.get(id)
    if not ex:
        return error("Exercise not found", 404)

    db.session.delete(ex)
    db.session.commit()
    return make_response(jsonify({"message": "Exercise deleted"}), 200)


@app.route("/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises", methods=["POST"])
def add_exercise(workout_id, exercise_id):
    workout = Workout.query.get(workout_id)
    if not workout:
        return error("Workout not found", 404)

    ex = Exercise.query.get(exercise_id)
    if not ex:
        return error("Exercise not found", 404)

    data = request.get_json() or {}
    data["workout_id"] = workout_id
    data["exercise_id"] = exercise_id

    try:
        loaded = workout_ex_schema.load(data)
    except Exception as e:
        return error("Schema validation failed", 400, str(e))

    we = WorkoutExercise(
        workout_id=workout_id,
        exercise_id=exercise_id,
        reps=loaded.get("reps"),
        sets=loaded.get("sets"),
        duration_seconds=loaded.get("duration_seconds"),
    )

    db.session.add(we)
    db.session.commit()

    workout = Workout.query.get(workout_id)
    return make_response(jsonify(workout_schema.dump(workout)), 201)


if __name__ == "__main__":
    app.run(port=5555, debug=True)
