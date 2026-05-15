#!/usr/bin/env python
"""Test marks predictor model"""
import sys
import os
root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(root, 'flask_student_app', 'flask_student_app'))

from app import app
from models.student import Student
from ml.marks_predictor import marks_predictor

with app.app_context():
    students = Student.query.all()
    print(f'Total students: {len(students)}')
    
    # Train model
    print('Training marks predictor...')
    loss = marks_predictor.train(students, epochs=1000, learning_rate=0.01)
    print(f'Final training loss: {loss:.4f}')
    
    # Test on a few students
    print('\n--- Predictions for sample students ---')
    for student in students[:5]:
        first_internal_avg, second_internal_avg, _ = marks_predictor.extract_internal_marks(student.marks)
        if first_internal_avg > 0 or second_internal_avg > 0:
            pred = marks_predictor.predict_final_marks(first_internal_avg, second_internal_avg)
            print(f'\nStudent: {student.name}')
            print(f'  1st Internal: {pred["first_internal"]}%')
            print(f'  2nd Internal: {pred["second_internal"]}%')
            print(f'  Predicted Final: {pred["predicted_marks"]}%')
            print(f'  Confidence: {pred["confidence"]*100:.1f}%')
            print(f'  Trend: {pred["trend"]}')
            rng = pred["potential_range"]
            print(f'  Range: {rng["min"]}% - {rng["max"]}%')
