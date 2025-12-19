from marshmallow import Schema, fields, validate, validates_schema, ValidationError


class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=2, max=80))
    category = fields.Str(required=True, validate=validate.Length(min=2, max=40))
    equipment_needed = fields.Bool(required=True)


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(required=True, load_only=True)
    exercise_id = fields.Int(required=True, load_only=True)

    reps = fields.Int(allow_none=True, validate=validate.Range(min=1))
    sets = fields.Int(allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(allow_none=True, validate=validate.Range(min=1))

    exercise = fields.Nested(ExerciseSchema, dump_only=True)

    @validates_schema
    def validate_metrics(self, data, **kwargs):
        if data.get("reps") is None and data.get("sets") is None and data.get("duration_seconds") is None:
            raise ValidationError("Provide reps, sets, or duration_seconds.")


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1, max=1440))
    notes = fields.Str(allow_none=True, validate=validate.Length(max=2000))

    workout_exercises = fields.Nested(WorkoutExerciseSchema, many=True, dump_only=True)
