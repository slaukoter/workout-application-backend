from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
from sqlalchemy import CheckConstraint, UniqueConstraint

db = SQLAlchemy()


class Exercise(db.Model):
    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    category = db.Column(db.String(40), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )

    workouts = db.relationship(
        "Workout",
        secondary="workout_exercises",
        back_populates="exercises",
        viewonly=True,
    )

    __table_args__ = (
        CheckConstraint("length(name) >= 2", name="ck_exercise_name_len"),
        CheckConstraint("length(category) >= 2", name="ck_exercise_category_len"),
    )

    @validates("name")
    def validate_name(self, _, value):
        if not value or not value.strip():
            raise ValueError("name is required")
        value = value.strip()
        if len(value) < 2 or len(value) > 80:
            raise ValueError("name must be 2-80 characters")
        return value

    @validates("category")
    def validate_category(self, _, value):
        if not value or not value.strip():
            raise ValueError("category is required")
        value = value.strip()
        if len(value) < 2 or len(value) > 40:
            raise ValueError("category must be 2-40 characters")
        return value


class Workout(db.Model):
    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )

    exercises = db.relationship(
        "Exercise",
        secondary="workout_exercises",
        back_populates="workouts",
        viewonly=True,
    )

    __table_args__ = (
        CheckConstraint("duration_minutes > 0", name="ck_workout_duration_positive"),
        CheckConstraint("duration_minutes <= 1440", name="ck_workout_duration_max"),
    )

    @validates("duration_minutes")
    def validate_duration_minutes(self, _, value):
        if value is None:
            raise ValueError("duration_minutes is required")
        if not isinstance(value, int):
            raise ValueError("duration_minutes must be an integer")
        if value <= 0:
            raise ValueError("duration_minutes must be > 0")
        if value > 1440:
            raise ValueError("duration_minutes must be <= 1440")
        return value

    @validates("notes")
    def validate_notes(self, _, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("notes must be a string")
        if len(value) > 2000:
            raise ValueError("notes must be <= 2000 chars")
        return value


class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)

    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    __table_args__ = (
        UniqueConstraint("workout_id", "exercise_id", name="uq_workout_exercise_pair"),
        CheckConstraint("reps IS NULL OR reps > 0", name="ck_reps_positive"),
        CheckConstraint("sets IS NULL OR sets > 0", name="ck_sets_positive"),
        CheckConstraint("duration_seconds IS NULL OR duration_seconds > 0", name="ck_duration_seconds_positive"),
    )

    @validates("reps")
    def validate_reps(self, _, value):
        if value is None:
            return None
        if not isinstance(value, int) or value <= 0:
            raise ValueError("reps must be a positive integer")
        return value

    @validates("sets")
    def validate_sets(self, _, value):
        if value is None:
            return None
        if not isinstance(value, int) or value <= 0:
            raise ValueError("sets must be a positive integer")
        return value

    @validates("duration_seconds")
    def validate_duration_seconds(self, _, value):
        if value is None:
            return None
        if not isinstance(value, int) or value <= 0:
            raise ValueError("duration_seconds must be a positive integer")
        return value
