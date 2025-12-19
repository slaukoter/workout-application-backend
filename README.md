# Workout API

A Flask + SQLAlchemy REST API for managing workouts, exercises, and adding exercises to workouts using a join table.

## Installation

pipenv install
pipenv shell

## Setup

cd server
flask db init
flask db migrate -m "initial migration"
flask db upgrade
python seed.py

## Run

python app.py

The server runs on:
http://127.0.0.1:5555

## Endpoints

- GET /workouts
- GET /workouts/<id>
- POST /workouts
- DELETE /workouts/<id>

- GET /exercises
- GET /exercises/<id>
- POST /exercises
- DELETE /exercises/<id>

- POST /workouts/<workout_id>/exercises/<exercise_id>/workout_exercises
