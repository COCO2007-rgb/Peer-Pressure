"""
Peerlytix - Application Entry Point
This file initializes the Flask application, sets up the database, 
and registers the web routes.
"""
from flask import Flask
from routes import register_routes
import db

# Initialize the Flask application
app = Flask(__name__)

# Step 1: Initialize the database schema and tables (MySQL)
db.init_db()

# Step 2: Register all application routes (Auth, Quizzes, Results, Admin)
register_routes(app)

if __name__ == "__main__":
    # Start the development server
    app.run(debug=True)
