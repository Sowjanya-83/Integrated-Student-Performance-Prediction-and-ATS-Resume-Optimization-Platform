"""
Script to add 10 students for each degree (BA, BCA, BCOM, BSC, BBA) with Pass result
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
from degrees import DEGREES, get_subjects
import random
from datetime import datetime

# Indian names - Boys
BOYS_NAMES = [
    "Arjun Kumar", "Rohan Sharma", "Aditya Singh", "Vikram Patel", "Akshat Desai",
    "Sanjay Nair", "Rahul Reddy", "Ankush Gupta", "Nitin Verma", "Harsh Joshi",
    "Aman Mishra", "Varun Chopra", "Priyanshu Yadav", "Yash Saxena", "Abhinav Chatterjee",
    "Karan Malhotra", "Rishabh Kumar", "Siddhant Iyer", "Tejas Menon", "Naveen Bhat",
    "Gautam Singh", "Prakash Rao", "Sandeep Kulkarni", "Rohit Verma", "Manish Dwivedi",
]

# Indian names - Girls
GIRLS_NAMES = [
    "Priya Sharma", "Anjali Gupta", "Divya Patel", "Sneha Nair", "Pooja Desai",
    "Isha Singh", "Neha Verma", "Ananya Reddy", "Riya Joshi", "Shreya Saxena",
    "Kritika Chatterjee", "Anu Malhotra", "Sakshi Kumar", "Meera Iyer", "Aisha Menon",
    "Disha Bhat", "Kavya Singh", "Madhavi Kulkarni", "Swati Verma", "Nikita Dwivedi",
    "Zara Khan", "Anamika Roy", "Bhavna Tripathi", "Tanya Arora", "Vanshika Bansal",
]

ALL_NAMES = BOYS_NAMES + GIRLS_NAMES

def generate_student_data(degree, semester, name, enrollment_number):
    """Generate realistic student data for a Pass student"""
    subjects = get_subjects(degree, semester)
    
    marks = {}
    
    # Subject marks (60-95 for Pass students)
    for subject in subjects:
        marks[subject] = round(random.uniform(60, 95), 0)
    
    # Add internal marks if applicable (simplified)
    for subject in subjects:
        marks[f"1st_Internal_{subject}"] = round(random.uniform(25, 40), 0)
        marks[f"2nd_Internal_{subject}"] = round(random.uniform(25, 40), 0)
    
    # Calculate percentage (average of subject marks)
    total_marks = sum(marks[s] for s in subjects)
    percentage = round(total_marks / len(subjects), 2)
    
    # Ensure percentage is in Pass range
    if percentage < 50:
        percentage = round(random.uniform(50, 70), 2)
    
    # Behavior score (70-95 for Pass students)
    behavior_score = round(random.uniform(70, 95), 2)
    
    # Attendance (75-100)
    attendance = random.randint(75, 100)
    
    return {
        'marks': marks,
        'percentage': percentage,
        'behavior_score': behavior_score,
        'attendance': attendance,
        'grade': 'B',  # Default grade for Pass
        'result': 'Pass',
        'is_predicted': True
    }

def add_students_for_degrees():
    """Add 10 students for each degree"""
    with app.app_context():
        degrees = ['BA', 'BCA', 'BCOM', 'BSC', 'BBA']
        
        total_added = 0
        
        for degree in degrees:
            print(f"Adding 10 students for {degree}...")
            
            # Get existing count for this degree to generate enrollment numbers
            existing_count = Student.query.filter_by(degree=degree).count()
            
            for i in range(10):
                # Select semester (1-6 randomly, but weighted towards 1-3)
                semester = random.choices([1, 2, 3, 4, 5, 6], weights=[0.3, 0.25, 0.2, 0.15, 0.07, 0.03])[0]
                
                # Generate enrollment number
                enrollment_number = f"{degree}{semester}{existing_count + i + 1:03d}"
                
                # Select name (ensure unique)
                available_names = [n for n in ALL_NAMES if not Student.query.filter_by(name=n).first()]
                if not available_names:
                    name = f"Student {degree} {existing_count + i + 1}"
                else:
                    name = random.choice(available_names)
                
                # Generate student data
                data = generate_student_data(degree, semester, name, enrollment_number)
                
                # Create student
                student = Student(
                    name=name,
                    degree=degree,
                    semester=str(semester),
                    enrollment_number=enrollment_number,
                    marks=data['marks'],
                    attendance=data['attendance'],
                    percentage=data['percentage'],
                    grade=data['grade'],
                    result=data['result'],
                    is_predicted=data['is_predicted'],
                    behavior_score=data['behavior_score']
                )
                
                db.session.add(student)
                total_added += 1
            
            print(f"  ✓ Added 10 students for {degree}")
        
        db.session.commit()
        print(f"\n✅ Successfully added {total_added} students total!")
        print("All new students have Pass result.")

if __name__ == "__main__":
    add_students_for_degrees()