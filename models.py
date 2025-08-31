# models.py
# This file will contain all of our database models.

from flask_sqlalchemy import SQLAlchemy

# Initialize the SQLAlchemy object here, but do NOT attach it to the app yet.
# We'll do that in app.py.
db = SQLAlchemy()

# Define the database model for students
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<Student {self.name}>'
