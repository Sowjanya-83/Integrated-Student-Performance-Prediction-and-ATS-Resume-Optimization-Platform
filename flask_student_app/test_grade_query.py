import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))
from app import app
from ml.ai_processor import LocalAIProcessor

with app.app_context():
    ai = LocalAIProcessor()
    question = 'Show grade B students from BCA'
    response = ai.process_question(question)
    print(response)
