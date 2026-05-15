"""
Script to flip all student pass/fail statuses:
- Pass students → Fail
- Fail students → Pass
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'flask_student_app'))

from app import app, db
from models.student import Student

def _flip_results_in_csv(csv_path):
    import csv

    if not os.path.exists(csv_path):
        return 0, 0

    with open(csv_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        rows = list(reader)
        fieldnames = reader.fieldnames

    pass_count = 0
    fail_count = 0
    for row in rows:
        result = (row.get("result") or "").strip()
        if result == "Pass":
            row["result"] = "Fail"
            row["grade"] = ""
            fail_count += 1
        elif result == "Fail":
            row["result"] = "Pass"
            if not row.get("grade") or not row["grade"].strip():
                row["grade"] = "C"
            pass_count += 1

    if fieldnames:
        with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    return pass_count, fail_count


def flip_pass_fail():
    """Flip all student pass/fail statuses"""
    with app.app_context():
        # Get all students
        students = Student.query.all()
        
        pass_count = 0
        fail_count = 0
        
        print(f"🔄 Flipping pass/fail status for {len(students)} students...\n")
        
        try:
            if students:
                for student in students:
                    if student.result == "Pass":
                        student.result = "Fail"
                        student.grade = ""
                        fail_count += 1
                    elif student.result == "Fail":
                        student.result = "Pass"
                        if not student.grade or not student.grade.strip():
                            student.grade = "C"
                        pass_count += 1
                db.session.commit()
            else:
                csv_path = os.path.join(os.path.dirname(__file__), 'flask_student_app', 'students_data_2026-04-20.csv')
                pass_count, fail_count = _flip_results_in_csv(csv_path)

            print("✅ Flip successful!")
            print(f"   • Converted {pass_count} passed students → Fail")
            print(f"   • Converted {fail_count} failed students → Pass")
            print(f"   • Total students updated: {pass_count + fail_count}")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error during flip: {e}")
            sys.exit(1)

if __name__ == "__main__":
    flip_pass_fail()
