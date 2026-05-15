"""
Script to seed 50 BCA Semester 1 students with Indian names and realistic marks
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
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

# BCA Sem 1 Subjects
SUBJECTS = ["Mathematics", "Programming in C", "Data Structures", 
            "Database Management Systems", "Computer Networks", "Operating Systems"]

def generate_student_data(name, index):
    """Generate realistic student data"""
    marks = {}
    
    # Subject marks (40-100)
    for subject in SUBJECTS:
        marks[subject] = round(random.uniform(45, 98), 0)
    
    # 1st Internal marks for each subject (20-40)
    for subject in SUBJECTS:
        marks[f"1st_Internal_{subject}"] = round(random.uniform(18, 40), 0)
    
    # 2nd Internal marks for each subject (20-40)
    for subject in SUBJECTS:
        marks[f"2nd_Internal_{subject}"] = round(random.uniform(18, 40), 0)
    
    # Calculate average percentage for display
    subject_marks = [marks[subj] for subj in SUBJECTS]
    percentage = round(sum(subject_marks) / len(subject_marks), 2)
    
    student = Student(
        name=name,
        degree="BCA",
        semester="1",
        enrollment_number=f"BCA2024{str(index+1).zfill(3)}",
        attendance=random.randint(70, 98),
        percentage=percentage,
        behavior_score=round(random.uniform(60, 95), 1),
        late_submissions=random.randint(0, 5),
        project_score=round(random.uniform(60, 95), 1),
        participation=round(random.uniform(60, 95), 1),
        assignment_quality=round(random.uniform(60, 95), 1),
    )
    
    # Set marks
    student.marks = marks
    
    return student

def seed_database():
    """Add 50 students to database"""
    with app.app_context():
        # Combine and shuffle names
        all_names = BOYS_NAMES + GIRLS_NAMES
        random.shuffle(all_names)
        
        # Take first 50 names
        selected_names = all_names[:50]
        
        print(f"🎓 Adding {len(selected_names)} BCA Semester 1 students...")
        
        try:
            for index, name in enumerate(selected_names):
                student = generate_student_data(name, index)
                db.session.add(student)
                
                if (index + 1) % 10 == 0:
                    print(f"   ✓ Added {index + 1}/50 students...")
            
            db.session.commit()
            print(f"\n✅ Successfully added 50 BCA Semester 1 students!")
            print(f"   📚 Subjects: {', '.join(SUBJECTS)}")
            print(f"   👥 Names: Mix of Indian boy and girl names")
            print(f"   📊 All details included: marks, internals, attendance, behavior, participation")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Error: {str(e)}")
            raise

if __name__ == "__main__":
    seed_database()
