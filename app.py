from flask import Flask, request, render_template, redirect, url_for, session # You need to import the 'session' object
from flask_bcrypt import Bcrypt
import os
from models import db, Student

# Create the Flask application instance
app = Flask(__name__)

# Configure the database
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db' 
base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'students.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'a_very_secret_and_long_random_key'

# Initialize the database and bcrypt
db.init_app(app)
bcrypt = Bcrypt(app)



# Create all database tables based on our models
# This will create the 'students.db' file if it doesn't exist
with app.app_context():
    db.create_all()

# Route to display all students and handle the 'Create' form
@app.route('/')
def index():
    students = Student.query.order_by(Student.id).all()
    return render_template('index.html', students = students)



# Route to display all students and handle the 'Create' form
@app.route('/register', methods = ['POST'])
def register_student():

    # If a POST request is received, it's a submission to add a new student
    if request.method == 'POST':
        name = request.form['name'].lower().strip()
        email = request.form['email'].lower()
        plain_password = request.form['password'] # Get the plain-text password from the form
        
        # HASH THE PASSWORD!
        # This is where Bcrypt does its magic. It salts and hashes the password in one go.
        hashed_password = bcrypt.generate_password_hash(plain_password).decode('utf-8')


        # Create a new Student object with the data from the form
        new_student = Student(name = name, email = email, password = hashed_password)

        try:
             # Add the new student to the database session
            db.session.add(new_student)

             # Commit the session to save the changes to the database
            db.session.commit()

            # Redirect back to the homepage to display the updated list
            return redirect(url_for('index'))
        except Exception as e:

            # If an error occurs (e.g., duplicate email), return an error messag
            return f'an error occurred: {e}'



# Route to display the update form and handle the 'Update' operation
# The <int:student_id> is a dynamic part of the URL, capturing the student's ID
@app.route('/update/<int:student_id>', methods = ['GET', 'POST'])
def update_student(student_id):
    
    if 'user_id' not in session:
        return redirect(url_for('index'))

    # Find the student with the given ID, or return a 404 error if not found
    student = Student.query.get_or_404(student_id)
   
   # If the request is a POST, it's a form submission to update the student
    if request.method == 'POST':

        # Update the student's attributes with the new data from the form
        student.name = request.form['name']
        student.email = request.form['email']

        try:
             # Commit the session to save the updated changes
            db.session.commit()

            # Redirect to the homepage
            return redirect(url_for('index'))
        except Exception as e:
            # Handle any errors during the update process
            return f'An error occurred: {e}'
    else:
         # If the request is a GET, render the update form, pre-filled with the s
        return render_template('update.html', student = student)


# Route to handle the 'Delete' operation
@app.route('/delete/<int:student_id>', methods = ['POST'])
def delete_student(student_id):
    # Find the student to be deleted
    student = Student.query.get_or_404(student_id)

    try:

        # Delete the student from the database session
        db.session.delete(student)

        # Commit the session to permanently remove the record
        db.session.commit()
        # Redirect to the homepage

        return redirect(url_for('index'))
    except Exception as e:
        # Handle any errors during the deletion process
        return f'An error occurred: {e}'

# A new route to handle the login form  
@app.route('/login', methods = ['GET', 'POST'])     
def login():
    
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Find the student with the given email
        student = Student.query.filter_by(email = email).first()

        
        # Check if the student exists AND if the password is correct
        if student and bcrypt.check_password_hash(student.password, password):

             # We are storing the student's unique ID in the session.
            session['user_id'] = student.id
            return render_template('dashboard.html', message = 'Login successful!!!', message_type = "success", name = student.name)
        else:
            # If the password is not correct, display an error message
            return render_template(
                'login.html',
                message="Login failed. Please check your email and password.",
                message_type="error"
            )
    # If it's a GET request, just display the login page
    return render_template('login.html')
        
@app.route('/logout', methods = ['GET', 'POST'])
def logout ():
    if 'user_id' in session:
        session.pop('user_id', None)
        return render_template('login.html', message = 'You have been logged out.', message_type = 'success')
    else:
        return render_template('login.html', message = 'You are not logged in.', message_type = 'error')        


if __name__ == '__main__':  
    app.run(debug=True)