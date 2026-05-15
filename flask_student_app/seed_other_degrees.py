"""
Script to seed BCA, BBA, BCOM, BSC students with 6 semesters each, 50 students per semester
"""
import sys
import os
import random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student
from degrees import get_subjects

# Indian names - comprehensive list
first_names = [
    'Aarav','Arjun','Rohan','Aditya','Vikram','Amit','Rahul','Karan','Nikhil','Vivek',
    'Siddharth','Raghav','Mayank','Harsh','Ankit','Ritesh','Kunal','Ishan','Rohit','Tejas',
    'Aniket','Sahil','Manish','Yash','Pranav','Aman','Neeraj','Sanjay','Karthik','Dev',
    'Sumit','Rajat','Aakash','Ravi','Abhinav','Sameer','Shivam','Pavan','Gaurav','Deepak',
    'Kiran','Lokesh','Mukul','Nitin','Pranay','Rakesh','Vishal','Yuvraj','Darshan','Bhavesh',
    'Charan','Dhanush','Girish','Hardeep','Jai','Kishore','Lalit','Mohit','Mohan','Tarun',
    'Uday','Varun','Yogesh','Akash','Bharat','Chirag','Dinesh','Gautam','Himanshu','Jatin',
    'Kamal','Lakshay','Milan','Om','Parth','Tushar','Umesh','Vipul','Ashwin','Bhupen',
    'Chandan','Darsh','Hitesh','Jatin','Kabir','Mahesh','Naveen','Omkar','Puneet','Rajan',
    'Shiv','Tanuj','Uttam','Vivek','Arun','Chetan','Dilip','Gagan','Harish','Jayant',
    'Kishan','Manav','Nirav','Priyesh','Raghav','Saket','Tejas','Udayan','Vikram','Adarsh',
    'Bhuvan','Chayan','Gopal','Hardik','Ishaan','Kanishk','Vijay','Yashraj','Armaan','Darshit',
    'Vedant','Aditya','Bhargav','Devansh','Hitendra','Ishwar','Jaspal','Laxman','Mayank','Nikhil',
    'Omkar','Prasenjit','Ranjit','Siddhant','Tushar','Uttam','Vijay','Yashraj','Aman','Bhuvanesh',
    'Chiranjiv','Darpan','Farhan','Girish','Hitesh','Ishant','Kabir','Manav','Nirav','Omkar',
    'Pritesh','Rohan','Shubham','Tanish','Uday','Vikram','Yash','Arun','Barun','Dilip',
]

female_names = [
    'Aanya','Ananya','Aditi','Anika','Anjali','Asha','Avni','Divya','Diya','Isha',
    'Jiya','Kavya','Kriti','Meera','Mira','Neha','Nisha','Nikita','Pooja','Priya',
    'Pallavi','Riya','Ritika','Sakshi','Shreya','Simran','Sneha','Sonali','Swati','Tanvi',
    'Tanya','Trisha','Vandana','Veena','Yamini','Yashika','Zara','Aaradhya','Bhavya','Charu',
    'Devika','Esha','Farah','Gauri','Harsha','Ira','Jhanvi','Kiran','Lata','Madhavi',
    'Megha','Nandini','Pallavi','Priyanka','Radhika','Rani','Rekha','Ritu','Sahana','Sandhya',
    'Sarika','Seema','Shalini','Shruti','Shweta','Smita','Sonia','Supriya','Swara','Tanushree',
    'Tara','Usha','Varsha','Vidya','Yamini','Zeenat','Aishwarya','Bhumika','Chandni','Deepa',
    'Ekta','Falguni','Gitanjali','Hina','Ila','Jaya','Kajal','Laxmi','Minal','Naina',
    'Priti','Richa','Ritu','Roshni','Sangeeta','Sarita','Sonia','Suhana','Tulika','Urmila',
    'Vidya','Yamini','Zoya','Aditi','Bhavana','Chitra','Divya','Esha','Gayatri','Hema',
    'Indira','Jhanvi','Khushi','Lekha','Malini','Nidhi','Padma','Richa','Sakshi','Sneha',
    'Swati','Tanya','Udita','Vaishali','Yashoda','Zeenat','Aarti','Bela','Diksha','Ekta',
    'Gargi','Hema','Ila','Juhi','Kajal','Leela','Mitali','Nisha','Pallavi','Ranjana',
    'Reva','Savita','Shreya','Tanvi','Urmi','Vandana','Yamini','Zoya',
]

INDIAN_NAMES = first_names + female_names

def generate_student_data(name, degree, semester, subjects, enrollment_number):
    """Generate realistic student data"""
    marks = {}
    
    # Subject marks (40-100)
    for subject in subjects:
        marks[subject] = round(random.uniform(45, 98), 0)
    
    # 1st Internal marks for each subject (20-40)
    for subject in subjects:
        marks[f"1st_Internal_{subject}"] = round(random.uniform(18, 40), 0)
    
    # 2nd Internal marks for each subject (20-40)
    for subject in subjects:
        marks[f"2nd_Internal_{subject}"] = round(random.uniform(18, 40), 0)
    
    # Calculate average percentage for display
    subject_marks = [marks[subj] for subj in subjects]
    percentage = round(sum(subject_marks) / len(subject_marks), 2)
    
    student = Student(
        name=name,
        degree=degree,
        semester=semester,
        enrollment_number=enrollment_number,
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

def seed_degrees():
    """Seed BCA, BBA, BCOM, BSC with 6 semesters each, 50 students per semester"""
    degrees_to_seed = ['BCA', 'BBA', 'BCOM', 'BSC']
    
    with app.app_context():
        total_added = 0
        
        for degree in degrees_to_seed:
            print(f"\n🎓 Seeding {degree} students...")
            
            # Shuffle names for each degree
            names_pool = INDIAN_NAMES.copy()
            random.shuffle(names_pool)
            name_index = 0
            
            for sem in range(1, 7):
                semester = str(sem)
                subjects = get_subjects(degree, semester)
                
                # Sort names alphabetically for this semester
                semester_names = sorted(names_pool[name_index:name_index+50])
                name_index += 50
                
                print(f"   Adding 50 students to {degree} Semester {sem}...")
                
                for idx, name in enumerate(semester_names):
                    enrollment_number = f"{degree}{sem}{idx+1:02d}"
                    student = generate_student_data(name, degree, semester, subjects, enrollment_number)
                    db.session.add(student)
                
                total_added += 50
            
            db.session.commit()
            print(f"✅ Added 300 {degree} students (50 per semester)")
        
        print(f"\n🎉 Total added: {total_added} students across {len(degrees_to_seed)} degrees")

if __name__ == "__main__":
    seed_degrees()