"""
Script to add A grade students (percentage >= 75%) to all 5 branches
"""
import sys
import os

# Add the inner flask_student_app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app', 'flask_student_app'))

from app import app, db
from models.student import Student
from degrees import get_subjects
import random

# Indian names
BOYS_NAMES = [
    "Arjun Kumar", "Rohan Sharma", "Aditya Singh", "Vikram Patel", "Akshat Desai",
    "Sanjay Nair", "Rahul Reddy", "Ankush Gupta", "Nitin Verma", "Harsh Joshi",
]

GIRLS_NAMES = [
    "Priya Sharma", "Anjali Gupta", "Divya Patel", "Sneha Nair", "Pooja Desai",
    "Isha Singh", "Neha Verma", "Ananya Reddy", "Riya Joshi", "Shreya Saxena",
]

DEGREES = ["BA", "BCA", "BCOM", "BSC", "BBA"]

def add_a_grade_students():
    """Add 2 A grade students to each of the 5 branches"""
    with app.app_context():
        added = 0
        
        for degree in DEGREES:
            for i in range(2):  # Add 2 students per degree
                # Alternate between boys and girls
                name_pool = BOYS_NAMES if i % 2 == 0 else GIRLS_NAMES
                name = f"{random.choice(name_pool)} ({degree})"
                
                # Get subjects for semester 1
                subjects = get_subjects(degree)
                
                # Generate marks for A grade (75-99%)
                marks = {}
                base_score = random.uniform(78, 98)
                for subject in subjects:
                    # Add some variation but keep all marks >= 75
                    subject_mark = base_score + random.uniform(-3, 3)
                    subject_mark = max(75, min(100, subject_mark))
                    marks[subject] = round(subject_mark, 1)
                
                # Calculate average percentage
                avg_percentage = sum(marks.values()) / len(marks)
                
                # Create student
                student = Student(
                    name=name,
                    degree=degree,
                    semester="1",
                    enrollment_number=f"A-{degree}-{i+1}",
                    attendance=random.randint(85, 100),
                    is_predicted=True,
                    percentage=round(avg_percentage, 2),
                    grade="A",
                    result="Pass"
                )
                student.marks = marks
                
                db.session.add(student)
                added += 1
                print(f"✓ Added: {name} ({degree}) - {round(avg_percentage, 2)}%")
        
        db.session.commit()
        print(f"\n✅ Successfully added {added} A grade students to all 5 branches!")

if __name__ == "__main__":
    add_a_grade_students()
