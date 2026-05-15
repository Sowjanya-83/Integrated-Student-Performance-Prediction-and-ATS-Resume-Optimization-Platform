import io
import os
import re
import csv
import json
import pickle
import numpy as np
import pandas as pd
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, Response
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

from models import db
from models.student import Student, Assignment, Admin
from degrees import DEGREES, DEGREE_ORDER, get_subjects
from ml.prediction import calculate_percentage
from ml.ai_processor import process_ai_question
from ml.marks_predictor import marks_predictor
model = pickle.load(open("e:/DCIM/flask_student_app/flask_student_app/pass_fail_model.pkl", "rb"))
le = pickle.load(open("e:/DCIM/flask_student_app/flask_student_app/label_encoder.pkl", "rb"))
# ── App setup ─────────────────────────────────────────────────────────────────

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

# Database: use SQLite by default, or DATABASE_URL if provided
db_url = os.getenv("DATABASE_URL")
base_dir = os.path.abspath(os.path.dirname(__file__))
if not db_url:
    sqlite_path = os.path.join(base_dir, "students.db")
    sqlite_path = os.path.normpath(sqlite_path)
    db_url = f"sqlite:///{sqlite_path}"

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "connect_args": {
        "timeout": 15,
        "check_same_thread": False,
    }
}

resume_upload_folder = os.path.join(base_dir, "static", "uploads", "resumes")
resume_upload_folder = os.path.join(base_dir, "static", "uploads", "resumes")
os.makedirs(resume_upload_folder, exist_ok=True)
app.config["STUDENT_RESUME_UPLOAD_FOLDER"] = resume_upload_folder
ALLOWED_RESUME_EXTENSIONS = {"pdf", "doc", "docx"}

def allowed_resume_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_RESUME_EXTENSIONS

db.init_app(app)

with app.app_context():
    db.create_all()
    # Train marks predictor on application startup
    try:
        students = Student.query.all()
        if students:
            marks_predictor.train(students, epochs=500, learning_rate=0.01)
            marks_predictor.train_subject_models(students, epochs=500, learning_rate=0.01)
            print("✓ Marks predictor models trained successfully")
    except Exception as e:
        print(f"⚠ Could not train marks predictor: {e}")


# ── Helpers ────────────────────────────────────────────────────────────────────



def get_subject_improvement_suggestion(subject, degree):
    """Get improvement suggestion based on subject and degree."""
    subject_lower = subject.lower()
    degree_upper = (degree or "").upper()
    
    # Programming subjects
    if any(keyword in subject_lower for keyword in ["programming", "c programming", "java", "python", "data structures"]):
        if degree_upper == "BCA":
            return "Practice coding daily, focus on algorithms and data structures"
        else:
            return "Learn basic programming concepts and practice regularly"
    
    # Database subjects
    elif any(keyword in subject_lower for keyword in ["database", "dbms", "sql"]):
        return "Practice SQL queries, understand normalization concepts"
    
    # Mathematics subjects
    elif any(keyword in subject_lower for keyword in ["mathematics", "math", "calculus", "algebra"]):
        return "Review fundamental concepts, practice problem-solving"
    
    # Networking subjects
    elif any(keyword in subject_lower for keyword in ["network", "computer networks"]):
        return "Study OSI model, TCP/IP protocols, and network security"
    
    # Operating Systems
    elif any(keyword in subject_lower for keyword in ["operating system", "os"]):
        return "Learn process scheduling, memory management, and file systems"
    
    # Business subjects
    elif any(keyword in subject_lower for keyword in ["accounting", "finance", "business", "management"]):
        return "Focus on practical applications and case studies"
    
    # Marketing subjects
    elif any(keyword in subject_lower for keyword in ["marketing", "advertising"]):
        return "Study market research, consumer behavior, and digital marketing"
    
    # General suggestion
    else:
        return "Review class notes, practice past questions, seek help from faculty"


def _pdf_escape(text):
    safe_text = str(text).encode('latin1', 'replace').decode('latin1')
    return safe_text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')


def _build_pdf_report(student, resume_info):
    # Manual PDF writer using built-in Type1 font and a modern graded report layout.
    width, height = 595, 842
    header = "Student Performance Report"
    generated = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    page_margin = 40
    content = [b"q\n"]

    def draw_text(x, y, text, size=12, color=(0, 0, 0), bold=False):
        font = "/F1"
        return b"".join([
            f"1 0 0 1 {x:.2f} {y:.2f} Tm\n".encode('latin1'),
            f"{font} {size} Tf\n".encode('latin1'),
            b"%.2f %.2f %.2f rg\n" % color,
            f"({_pdf_escape(text)}) Tj\n".encode('latin1'),
        ])

    def draw_rect(x, y, w, h, color):
        return b"".join([
            f"{color[0]:.2f} {color[1]:.2f} {color[2]:.2f} rg\n".encode('latin1'),
            f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re\n".encode('latin1'),
            b"f\n",
        ])

    def draw_line(x1, y1, x2, y2, width_line=1):
        return b"".join([
            f"{width_line:.2f} w\n".encode('latin1'),
            f"{x1:.2f} {y1:.2f} m\n".encode('latin1'),
            f"{x2:.2f} {y2:.2f} l\n".encode('latin1'),
            b"S\n",
        ])

    # Report container background
    content.append(draw_rect(page_margin, page_margin, width - page_margin * 2, height - page_margin * 2, (1.0, 1.0, 1.0)))

    # Header section
    header_height = 90
    header_y = height - page_margin - header_height
    content.append(draw_rect(page_margin, header_y, width - page_margin * 2, header_height, (0.05, 0.27, 0.52)))
    content.append(draw_text(page_margin + 24, header_y + header_height - 30, header, 24, (1, 1, 1)))
    content.append(draw_text(width - page_margin - 180, header_y + header_height - 24, generated, 10, (0.88, 0.93, 0.98)))
    content.append(draw_text(width - page_margin - 180, header_y + header_height - 42, f"Student ID: {student.id}", 10, (0.88, 0.93, 0.98)))
    current_y = header_y - 20

    # Student info card
    info_h = 110
    content.append(draw_rect(page_margin, current_y - info_h, width - page_margin * 2, info_h, (0.95, 0.97, 0.99)))
    content.append(draw_rect(page_margin, current_y - info_h, 10, info_h, (1.0, 0.77, 0.31)))
    content.append(draw_text(page_margin + 22, current_y - 26, "Student Information", 14, (0.09, 0.17, 0.33)))
    student_info = [
        ("Name", student.name),
        ("Degree", student.degree),
        ("Semester", student.semester),
        ("Enrollment", student.enrollment_number or "N/A"),
    ]
    info_y = current_y - 46
    for label, value in student_info:
        content.append(draw_text(page_margin + 22, info_y, f"{label}: {value}", 10, (0.16, 0.22, 0.28)))
        info_y -= 18
    current_y -= info_h + 20

    # Academic summary cards
    summary_fields = [
        ("Grade", student.grade or "N/A"),
        ("Percentage", f"{student.percentage if student.percentage is not None else 'N/A'}%"),
        ("Result", student.result or "N/A"),
        ("Performance", student.performance_category or "N/A"),
    ]
    card_w = (width - page_margin * 2 - 45) / 4
    card_x = page_margin
    card_y = current_y - 110
    for label, value in summary_fields:
        content.append(draw_rect(card_x, card_y, card_w, 90, (1.0, 1.0, 1.0)))
        content.append(draw_rect(card_x, card_y, card_w, 28, (0.94, 0.97, 0.99)))
        content.append(draw_text(card_x + 14, card_y + 58, label, 9, (0.34, 0.55, 0.72)))
        content.append(draw_text(card_x + 14, card_y + 28, value, 18, (0.11, 0.31, 0.53)))
        card_x += card_w + 15
    current_y = card_y - 30

    # Filter subjects with marks below 50%
    low_marks = {subj: score for subj, score in student.marks.items() 
                 if isinstance(score, (int, float)) and score < 50 and not subj.startswith('1st_Internal_') and not subj.startswith('2nd_Internal_')}
    
    if low_marks:
        # Areas needing improvement section title
        section_title_y = current_y
        content.append(draw_text(page_margin + 14, section_title_y, "Areas Needing Improvement", 14, (0.08, 0.16, 0.35)))
        content.append(draw_rect(page_margin + 2, section_title_y - 6, 4, 18, (0.75, 0.28, 0.20)))
        current_y -= 30

        # Subject marks table wrapper for low marks
        table_left = page_margin
        table_width_inner = width - page_margin * 2
        table_header_h = 28
        content.append(draw_rect(table_left, current_y - table_header_h, table_width_inner, table_header_h, (0.94, 0.97, 0.99)))
        content.append(draw_text(table_left + 16, current_y - 10, "Subject", 11, (0.08, 0.16, 0.35)))
        content.append(draw_text(table_left + 200, current_y - 10, "Score", 11, (0.08, 0.16, 0.35)))
        content.append(draw_text(table_left + 280, current_y - 10, "Improvement Needed", 11, (0.08, 0.16, 0.35)))
        row_y = current_y - table_header_h
        row_height = 32  # Increased height for improvement text
        
        for idx, (subj, score) in enumerate(low_marks.items()):
            row_y -= row_height
            fill = (0.99, 0.99, 0.99) if idx % 2 == 0 else (1.0, 1.0, 1.0)
            content.append(draw_rect(table_left, row_y, table_width_inner, row_height, fill))
            content.append(draw_text(table_left + 16, row_y + 12, subj, 10, (0.12, 0.16, 0.22)))
            score_value = f"{score}%"
            content.append(draw_text(table_left + 200, row_y + 12, score_value, 10, (0.75, 0.28, 0.20)))
            
            # Get improvement suggestion
            improvement = get_subject_improvement_suggestion(subj, student.degree)
            content.append(draw_text(table_left + 280, row_y + 12, improvement, 9, (0.34, 0.55, 0.72)))
        
        current_y = row_y - 30

    # Resume analysis section
    if resume_info:
        content.append(draw_text(page_margin + 14, current_y, "Resume Analysis", 14, (0.08, 0.16, 0.35)))
        content.append(draw_rect(page_margin + 2, current_y - 6, 4, 18, (1.0, 0.67, 0.26)))
        current_y -= 26
        panel_height = 150
        content.append(draw_rect(page_margin, current_y - panel_height, width - page_margin * 2, panel_height, (0.99, 0.95, 0.88)))
        content.append(draw_rect(page_margin, current_y - panel_height, 8, panel_height, (1.0, 0.67, 0.26)))
        skills = resume_info.get('skills') or []
        if isinstance(skills, str):
            skills = [skills]
        resume_fields = [
            ("Selected role", resume_info.get('target_role', 'N/A')),
            ("ATS Resume Score", f"{resume_info.get('score', 'N/A')}%"),
            ("Resume rating", resume_info.get('label', 'N/A')),
            ("Recommendation", resume_info.get('recommendation', 'N/A')),
            ("Top skills to improve", ", ".join(skills) if skills else "N/A"),
        ]
        resume_y = current_y - 28
        for label, value in resume_fields:
            content.append(draw_text(page_margin + 20, resume_y, f"{label}: {value}", 10, (0.16, 0.16, 0.16)))
            resume_y -= 16
        current_y -= panel_height + 20

    # Footer
    footer_text = "This report is generated by the student performance system."
    content.append(draw_rect(page_margin, page_margin + 10, width - page_margin * 2, 40, (0.95, 0.98, 1.0)))
    content.append(draw_text(page_margin + 20, page_margin + 30, footer_text, 9, (0.41, 0.57, 0.68)))
    content.append(b"Q\n")
    content.append(b"ET\n")
    content_bytes = b"".join(content)

    objects = []
    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    def write_obj(obj_num, body_bytes):
        objects.append((len(pdf), obj_num))
        pdf.extend(f"{obj_num} 0 obj\n".encode('latin1'))
        pdf.extend(body_bytes)
        if not body_bytes.endswith(b"\n"):
            pdf.extend(b"\n")
        pdf.extend(b"endobj\n")

    write_obj(1, b"<< /Type /Catalog /Pages 2 0 R >>\n")
    write_obj(2, b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>\n")
    page_dict = (
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>\n"
    )
    write_obj(3, page_dict)
    write_obj(4, b"<< /Length %d >>\nstream\n" % len(content_bytes) + content_bytes + b"endstream\n")
    write_obj(5, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\n")

    xref_offset = len(pdf)
    pdf.extend(b"xref\n")
    pdf.extend(f"0 {len(objects)+1}\n".encode('latin1'))
    pdf.extend(b"0000000000 65535 f \n")
    for offset, obj_num in objects:
        pdf.extend(f"{offset:010d} 00000 n \n".encode('latin1'))
    pdf.extend(b"trailer\n")
    pdf.extend(f"<< /Size {len(objects)+1} /Root 1 0 R >>\n".encode('latin1'))
    pdf.extend(b"startxref\n")
    pdf.extend(f"{xref_offset}\n".encode('latin1'))
    pdf.extend(b"%%EOF\n")

    return bytes(pdf)


def _build_text_report(student, resume_info):
    def fmt(value, digits=2):
        if value is None:
            return "N/A"
        try:
            return f"{float(value):.{digits}f}"
        except (ValueError, TypeError):
            return str(value)

    lines = [
        "Student Performance Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        f"Name: {student.name}",
        f"Degree: {student.degree}",
        f"Semester: {student.semester}",
        f"Enrollment Number: {student.enrollment_number or 'N/A'}",
        "",
        "Academic Summary:",
        f"  Grade: {student.grade or 'N/A'}",
        f"  Percentage: {fmt(student.percentage, 2)}",
        f"  Performance: {student.performance_category or 'N/A'}",
        f"  CGPA: {fmt(student.cgpa, 2)}",
        f"  Result: {student.result or 'N/A'}",
        f"  Attendance: {student.attendance if student.attendance is not None else 'N/A'}%",
        "",
        "Subject Performance:",
    ]
    
    # Get all subjects with ratings
    subject_marks = {subj: score for subj, score in student.marks.items() 
                     if not subj.startswith('1st_Internal_') and not subj.startswith('2nd_Internal_') and isinstance(score, (int, float))}
    
    if subject_marks:
        for subj, score in subject_marks.items():
            score_text = f"{float(score):.1f}" if score is not None else "N/A"
            if score >= 90:
                rating = "Excellent"
            elif score >= 80:
                rating = "Good"
            elif score >= 50:
                rating = "Satisfactory"
            else:
                rating = "Needs Improvement"
            lines.append(f"  - {subj}: {score_text}% ({rating})")
    else:
        lines.append("  - No subjects data available")
    
    lines.append("")
    # Filter subjects with marks below 50%
    low_marks = {subj: score for subj, score in student.marks.items() 
                 if isinstance(score, (int, float)) and score < 50 and not subj.startswith('1st_Internal_') and not subj.startswith('2nd_Internal_')}
    
    if low_marks:
        lines.append("Areas Needing Improvement:")
        for subj, score in low_marks.items():
            score_text = f"{float(score):.1f}" if score is not None else "N/A"
            improvement = get_subject_improvement_suggestion(subj, student.degree)
            lines.append(f"  - {subj}: {score_text}% - {improvement}")
    else:
        lines.append("No subjects below 50% - Great performance!")

    if resume_info:
        skills = resume_info.get("skills") or []
        if isinstance(skills, str):
            skills = [skills]
        lines.extend([
            "",
            "Resume Analysis:",
            f"  Target Role: {resume_info.get('target_role') or 'N/A'}",
            f"  Resume Score: {resume_info.get('score') if resume_info.get('score') is not None else 'N/A'}",
            f"  Resume Rating: {resume_info.get('label') or 'N/A'}",
            f"  Recommendation: {resume_info.get('recommendation') or 'N/A'}",
            "  Top Skills:",
        ])
        if skills:
            for skill in skills:
                lines.append(f"    - {skill}")
        else:
            lines.append("    - N/A")

    return "\n".join(lines)


def get_student_career_recommendation(student):
    category = student.performance_category or "Low"
    degree = (student.degree or "").upper()

    if category == "High":
        if degree == "BCA":
            recommendation = "Your strong performance makes you a great fit for software development internships, full-stack roles, or data analyst positions."
        elif degree == "BCOM":
            recommendation = "Consider roles in finance, accounting, business analysis, or management trainee programs."
        elif degree == "BBA":
            recommendation = "Explore business analyst, marketing, operations, or product management internships."
        elif degree == "BA":
            recommendation = "Focus on research, content strategy, communication, or creative analyst roles."
        else:
            recommendation = "Your performance is strong. Pursue internships and advanced roles aligned to your interests and degree."
        tips = [
            "Keep your resume updated with projects, internships, and achievements.",
            "Prepare with mock interviews and strong technical/business examples.",
            "Network with industry mentors for guidance in your chosen field."
        ]
    elif category == "Medium":
        if degree == "BCA":
            recommendation = "Improve your coding and project skills to qualify for developer internships and technical support roles."
        elif degree == "BCOM":
            recommendation = "Strengthen accounting, finance, and Excel skills for internship roles in finance or operations."
        elif degree == "BBA":
            recommendation = "Build marketing, analytics, and business communication skills for entry-level roles."
        elif degree == "BA":
            recommendation = "Work on communication, research, and content creation skills for analyst or creative roles."
        else:
            recommendation = "Focus on skill-building and practical experience to improve your job readiness."
        tips = [
            "Complete online courses and certifications relevant to your career choice.",
            "Focus on consistent assignment submission and attendance.",
            "Start a small project or internship to gain practical experience."
        ]
    else:
        recommendation = "Strengthen your fundamentals and complete assignments on time to improve your career readiness."
        tips = [
            "Attend classes and revise weak subjects regularly.",
            "Submit assignments on time and ask for help when needed.",
            "Practice resume writing and interview preparation for entry-level roles."
        ]

    return recommendation, tips


def get_role_skill_recommendation(target_role, student):
    role = (target_role or "").strip().lower()
    degree = (student.degree or "").upper()

    if any(keyword in role for keyword in ["software", "developer", "programmer", "full-stack", "backend", "frontend"]):
        recommendation = "For a software role, strengthen coding, project experience, and problem-solving skills."
        skills = ["Python or Java", "Data structures and algorithms", "Web development (HTML/CSS/JS)", "Version control (Git)", "Database fundamentals"]
    elif any(keyword in role for keyword in ["data", "analyst", "business analyst", "data science"]):
        recommendation = "For an analyst role, focus on data handling, reporting, and business insight skills."
        skills = ["Excel/Google Sheets", "SQL", "Data visualization", "Basic statistics", "Business communication"]
    elif any(keyword in role for keyword in ["finance", "accountant", "tax", "audit"]):
        recommendation = "For finance roles, build accounting knowledge, Excel skills, and financial reporting experience."
        skills = ["Accounting principles", "Excel modeling", "Financial analysis", "GST/Tax basics", "Business communication"]
    elif any(keyword in role for keyword in ["marketing", "product", "brand", "sales"]):
        recommendation = "For marketing and product roles, improve your digital marketing, analytics, and communication skills."
        skills = ["Digital marketing", "Content creation", "Analytics tools", "Market research", "Communication skills"]
    elif any(keyword in role for keyword in ["hr", "human resources", "recruitment"]):
        recommendation = "For HR roles, strengthen your people skills, interview techniques, and HR process knowledge."
        skills = ["Recruitment process", "Employee communication", "HR policies", "Interview coordination", "Conflict resolution"]
    elif any(keyword in role for keyword in ["content", "writer", "creative", "editing"]):
        recommendation = "For content roles, focus on writing quality, research ability, and storytelling skills."
        skills = ["Writing and editing", "Research skills", "Content strategy", "SEO basics", "Creative communication"]
    else:
        recommendation = "Choose a clear role and demonstrate the skills employers expect for that position. Build practical experience and a strong resume."
        skills = ["Clear target role", "Relevant project experience", "Resume presentation", "Communication skills", "Interview preparation"]

    # Optionally tailor recommendation by degree
    if degree == "BCA" and "software" in recommendation.lower():
        recommendation += " As a BCA student, highlight your programming projects and relevant internships."
    if degree in ["BBA", "BCOM"] and "analysis" in recommendation.lower():
        recommendation += " Use your business training to showcase analytical and reporting ability."

    return recommendation, skills


def get_resume_score(target_role, student):
    base_score = float(student.percentage or 55)
    role = (target_role or "").strip().lower()
    degree = (student.degree or "").upper()

    if any(keyword in role for keyword in ["software", "developer", "programmer", "full-stack", "backend", "frontend"]):
        if degree == "BCA":
            bonus = 12
        else:
            bonus = 6
    elif any(keyword in role for keyword in ["data", "analyst", "business analyst", "data science"]):
        bonus = 8 if degree in ["BCA", "BBA", "BCOM"] else 5
    elif any(keyword in role for keyword in ["finance", "accountant", "tax", "audit"]):
        bonus = 7 if degree == "BCOM" else 4
    elif any(keyword in role for keyword in ["marketing", "product", "brand", "sales"]):
        bonus = 7 if degree == "BBA" else 4
    elif any(keyword in role for keyword in ["hr", "human resources", "recruitment"]):
        bonus = 6
    elif any(keyword in role for keyword in ["content", "writer", "creative", "editing"]):
        bonus = 6
    else:
        bonus = 4

    raw_score = min(max(base_score + bonus, 30), 100)
    score = round(raw_score)

    if score >= 80:
        label = "Strong resume fit"
    elif score >= 60:
        label = "Good resume fit"
    elif score >= 45:
        label = "Needs improvement"
    else:
        label = "Work on your resume"

    return score, label


def semester_to_year(semester):
    try:
        sem = int(str(semester).strip())
    except (ValueError, TypeError):
        return None
    if sem in (1, 2):
        return 1
    if sem in (3, 4):
        return 2
    if sem in (5, 6):
        return 3
    return None


def _flip_results_in_csv():
    csv_path = os.path.join(base_dir, "students_data_2026-04-20.csv")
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


def build_degree_summary(students, include_years=False):
    deg_stats = {}
    for s in students:
        if s.degree not in deg_stats:
            deg_stats[s.degree] = {"pass": 0, "fail": 0, "total": 0, "sum_pct": 0, "students": []}
        deg_stats[s.degree]["total"] += 1
        deg_stats[s.degree]["sum_pct"] += s.percentage or 0
        if s.result == "Pass":
            deg_stats[s.degree]["pass"] += 1
        else:
            deg_stats[s.degree]["fail"] += 1
        deg_stats[s.degree]["students"].append(s)

    summary = []
    for deg in DEGREE_ORDER:
        v = deg_stats.get(deg, {"pass": 0, "fail": 0, "total": 0, "sum_pct": 0, "students": []})
        avg = round(v["sum_pct"] / v["total"], 1) if v["total"] > 0 else 0
        pass_rate_deg = round(v["pass"] / v["total"] * 100) if v["total"] > 0 else 0
        item = {
            "degree": deg,
            "fullName": DEGREES[deg]["fullName"],
            "total": v["total"],
            "pass": v["pass"],
            "fail": v["fail"],
            "avg_pct": avg,
            "pass_rate": pass_rate_deg,
            "predicted_total": v["total"],
        }
        if include_years:
            years = []
            for year in (1, 2, 3):
                year_students = [s for s in v["students"] if semester_to_year(s.semester) == year]
                total_year = len(year_students)
                passed_year = len([s for s in year_students if s.result == "Pass"])
                failed_year = len([s for s in year_students if s.result == "Fail"])
                year_avg = round(
                    sum(s.percentage or 0 for s in year_students) / len([s for s in year_students if s.percentage is not None]),
                    1,
                ) if total_year else 0
                pass_rate_year = round(passed_year / total_year * 100) if total_year else 0
                years.append({
                    "year": year,
                    "total": total_year,
                    "pass": passed_year,
                    "fail": failed_year,
                    "avg_pct": year_avg,
                    "pass_rate": pass_rate_year,
                })
            item["years"] = years
        summary.append(item)
    return summary


def degree_badge_color(degree):
    colors = {
        "BA":   ("bg-violet", "#7c3aed"),
        "BCA":  ("bg-blue",   "#2563eb"),
        "BCOM": ("bg-amber",  "#d97706"),
        "BBA":  ("bg-green",  "#16a34a"),
    }
    return colors.get(degree, ("bg-gray", "#6b7280"))


app.jinja_env.globals["degree_badge_color"] = degree_badge_color
app.jinja_env.globals["DEGREES"] = DEGREES
app.jinja_env.globals["DEGREE_ORDER"] = DEGREE_ORDER


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    if not session.get("logged_in"):
        return render_template("about.html")
    if session.get("role") == "admin":
        return redirect(url_for("dashboard"))
    if session.get("role") == "student":
        return redirect(url_for("student_dashboard"))
    return render_template("about.html")


@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    students = Student.query.all()
    predicted = [s for s in students if s.is_predicted]
    passed = [s for s in predicted if s.result == "Pass"]

    pass_rate = round(len(passed) / len(predicted) * 100) if predicted else 0
    avg_pct = round(
        sum(s.percentage for s in predicted if s.percentage) / len([p for p in predicted if p.percentage]), 1
    ) if [p for p in predicted if p.percentage] else 0
    avg_att = round(sum(s.attendance for s in students) / len(students)) if students else 0

    deg_summary = build_degree_summary(students, include_years=False)

    # Chart data (JSON for Chart.js)
    bar_labels = [d["degree"] for d in deg_summary]
    bar_data   = [d["avg_pct"] for d in deg_summary]
    pie_data   = [len(passed), max(0, len(predicted) - len(passed))]

    students_by_degree = {
        deg: [s.to_dict() for s in students if s.degree == deg]
        for deg in DEGREE_ORDER
    }

    return render_template(
        "dashboard.html",
        total=len(students),
        predicted_count=len(predicted),
        unpredicted_count=len(students) - len(predicted),
        passed=len(passed),
        pass_rate=pass_rate,
        avg_pct=avg_pct,
        avg_att=avg_att,
        deg_summary=deg_summary,
        bar_labels=json.dumps(bar_labels),
        bar_data=json.dumps(bar_data),
        pie_data=json.dumps(pie_data),
        students_by_degree=students_by_degree,
        username=session.get("username"),
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # Determine role based on which field is filled
        role = "admin" if request.form.get("username") else "student"
        
        college_name = request.form.get("college_name", "EduPredict Academy").strip() or "EduPredict Academy"
        password = request.form.get("password", "").strip()
        
        if role == "student":
            # Student login using enrollment_number and password
            enrollment_number = request.form.get("enrollment_number", "").strip()
            
            if not enrollment_number or not password:
                flash("Enrollment number and password are required.", "danger")
                return render_template("login.html", initial_role=role)
            
            student = Student.query.filter_by(enrollment_number=enrollment_number).first()
            if student and student.password == password:
                session["college_name"] = college_name
                session["enrollment_number"] = enrollment_number
                session["role"] = "student"
                session["student_id"] = student.id
                session["logged_in"] = True
                flash(f"Welcome back, {student.name}!", "success")
                return redirect(url_for("student_dashboard"))
            else:
                flash("Invalid enrollment number or password.", "danger")
                return render_template("login.html", initial_role=role)
        else:
            # Admin login - check against registered admins
            username = request.form.get("username", "").strip()
            
            if not username or not password:
                flash("Username and password are required.", "danger")
                return render_template("login.html", initial_role=role)
            
            admin = Admin.query.filter_by(username=username).first()
            if admin and admin.password == password:
                session["college_name"] = college_name
                session["username"] = username
                session["role"] = role
                session["admin_id"] = admin.id
                session["logged_in"] = True
                flash(f"Welcome back, {admin.name}!", "success")
                return redirect(url_for("dashboard"))
            else:
                flash("Invalid username or password.", "danger")
                return render_template("login.html", initial_role=role)

    # For GET request, check URL parameter
    initial_role = request.args.get("role", "student").strip().lower()
    if initial_role not in ("student", "admin"):
        initial_role = "student"
    
    return render_template("login.html", initial_role=initial_role)


@app.route("/register", methods=["POST"])
def register():
    college_name = request.form.get("college_name", "EduPredict Academy").strip() or "EduPredict Academy"
    name = request.form.get("name", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()

    if not name or not username or not password or password != confirm_password:
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
        else:
            flash("All registration fields are required.", "danger")
        return render_template("login.html")

    # Check if username already exists
    existing_admin = Admin.query.filter_by(username=username).first()
    if existing_admin:
        flash("Username already exists. Please choose a different username.", "danger")
        return render_template("login.html")

    # Create new admin
    new_admin = Admin(name=name, username=username, password=password)
    db.session.add(new_admin)
    db.session.commit()

    flash("Admin account created successfully. Please login with your username and password.", "success")
    return redirect(url_for("login", role="admin"))


@app.route("/student_register", methods=["POST"])
def student_register():
    enrollment_number = request.form.get("enrollment_number", "").strip()
    password = request.form.get("password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()

    if not enrollment_number or not password or password != confirm_password:
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
        else:
            flash("Enrollment number and password are required.", "danger")
        return render_template("login.html")

    student = Student.query.filter_by(enrollment_number=enrollment_number).first()
    if not student:
        flash("Enrollment number not found. Please contact admin.", "danger")
        return render_template("login.html")

    if student.password:
        flash("Account already registered. Please login.", "danger")
        return render_template("login.html")

    student.password = password
    db.session.commit()

    flash("Account created successfully. Please login with your enrollment number and password.", "success")
    return redirect(url_for("login"))


@app.route("/student_dashboard")
def student_dashboard():
    if not session.get("logged_in") or session.get("role") != "student":
        flash("Please login as student.", "danger")
        return redirect(url_for("login"))

    student_id = session.get("student_id")
    student = Student.query.get(student_id)
    if not student:
        flash("Student session expired. Please login again.", "danger")
        return redirect(url_for("login"))

    return render_template("student_dashboard.html", student=student)


@app.route("/student_resume", methods=["GET", "POST"])
def student_resume():
    if not session.get("logged_in") or session.get("role") != "student":
        flash("Please login as student to upload a resume.", "danger")
        return redirect(url_for("login"))

    student_id = session.get("student_id")
    student = Student.query.get(student_id)
    if not student:
        flash("Student session expired. Please login again.", "danger")
        return redirect(url_for("login"))

    if request.method == "POST":
        if "resume_file" not in request.files:
            flash("No resume file selected.", "danger")
            return redirect(url_for("student_resume"))

        file = request.files["resume_file"]
        if file.filename == "":
            flash("No resume file selected.", "danger")
            return redirect(url_for("student_resume"))

        if not allowed_resume_file(file.filename):
            flash("Allowed resume formats: PDF, DOC, DOCX.", "danger")
            return redirect(url_for("student_resume"))

        target_role = request.form.get("target_role", "").strip()
        if not target_role:
            flash("Please select the role you are applying for.", "danger")
            return redirect(url_for("student_resume"))

        filename = secure_filename(file.filename)
        filename = f"student_{student_id}_{int(datetime.now().timestamp())}_{filename}"
        save_path = os.path.join(app.config["STUDENT_RESUME_UPLOAD_FOLDER"], filename)
        file.save(save_path)

        session["resume_path"] = os.path.join("uploads", "resumes", filename).replace('\\', '/')
        session["resume_target_role"] = target_role
        role_recommendation, role_skills = get_role_skill_recommendation(target_role, student)
        resume_score, resume_score_label = get_resume_score(target_role, student)
        session["resume_role_recommendation"] = role_recommendation
        session["resume_role_skills"] = role_skills
        session["resume_score"] = resume_score
        session["resume_score_label"] = resume_score_label
        session["resume_review_ready"] = True

        student.resume_target_role = target_role
        student.resume_score = resume_score
        student.resume_score_label = resume_score_label
        student.resume_role_recommendation = role_recommendation
        student.resume_role_skills = role_skills
        db.session.commit()

        flash("Resume uploaded successfully. See skill recommendations below.", "success")
        return redirect(url_for("student_resume"))

    resume_review_ready = session.get("resume_review_ready", False)
    resume_path = session.get("resume_path")
    resume_target_role = session.get("resume_target_role")
    resume_role_recommendation = session.get("resume_role_recommendation")
    resume_role_skills = session.get("resume_role_skills", [])
    resume_score = session.get("resume_score")
    resume_score_label = session.get("resume_score_label")

    return render_template(
        "student_resume.html",
        resume_path=resume_path,
        resume_target_role=resume_target_role,
        resume_role_recommendation=resume_role_recommendation,
        resume_role_skills=resume_role_skills,
        resume_score=resume_score,
        resume_score_label=resume_score_label,
        resume_review_ready=resume_review_ready,
    )


@app.route("/average-score-chart")
def average_score_chart():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    students = Student.query.all()
    predicted = [s for s in students if s.is_predicted]
    passed = [s for s in predicted if s.result == "Pass"]
    deg_summary = build_degree_summary(predicted, include_years=False)

    bar_labels = [d["degree"] for d in deg_summary]
    pass_rate_data = [d["pass_rate"] for d in deg_summary]
    pie_data = [len(passed), max(0, len(predicted) - len(passed))]

    top_students = sorted(predicted, key=lambda s: s.percentage or 0, reverse=True)[:3]
    bottom_students = sorted(predicted, key=lambda s: s.percentage or 0)[:3]

    return render_template(
        "average_score_chart.html",
        bar_labels=json.dumps(bar_labels),
        pass_rate_data=json.dumps(pass_rate_data),
        pie_data=json.dumps(pie_data),
        top_students=[{"name": s.name, "percentage": s.percentage or 0, "degree": s.degree} for s in top_students],
        bottom_students=[{"name": s.name, "percentage": s.percentage or 0, "degree": s.degree} for s in bottom_students],
    )


@app.route("/degree-statistics")
def degree_statistics():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    predicted = Student.query.filter_by(is_predicted=True).all()
    deg_summary = build_degree_summary(predicted, include_years=True)
    return render_template("degree_statistics.html", deg_summary=deg_summary)


@app.route("/students")
def students():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    search = request.args.get("search", "").strip()
    degree_filter = request.args.get("degree", "")

    query = Student.query
    if search:
        query = query.filter(Student.name.ilike(f"%{search}%"))
    if degree_filter:
        query = query.filter_by(degree=degree_filter)

    all_students = query.order_by(Student.degree, Student.semester, Student.name).all()

    # Group by degree and semester in defined order
    grouped = {}
    for s in all_students:
        grouped.setdefault(s.degree, {}).setdefault(s.semester, []).append(s)

    ordered_groups = []
    for deg in DEGREE_ORDER:
        if deg in grouped:
            semesters = grouped[deg]
            sorted_semesters = sorted(semesters.items(), key=lambda item: int(item[0]) if item[0].isdigit() else item[0])
            ordered_groups.append((deg, sorted_semesters))

    return render_template(
        "students.html",
        ordered_groups=ordered_groups,
        search=search,
        degree_filter=degree_filter,
        degrees=DEGREES,
    )


@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    if request.method == "POST":
        degree = request.form.get("degree", "")
        semester = request.form.get("semester", "1")
        marks = {}
        internal_marks = {}
        
        subjects = get_subjects(degree, semester)
        
        # Collect internal marks and calculate semester marks
        for subj in subjects:
            first_internal_key = f"first_internal_{subj}"
            second_internal_key = f"second_internal_{subj}"
            
            first_internal = request.form.get(first_internal_key, "0")
            second_internal = request.form.get(second_internal_key, "0")
            
            try:
                first_val = float(first_internal)
                second_val = float(second_internal)
                
                # Store internal marks
                internal_marks[f"1st_Internal_{subj}"] = first_val
                internal_marks[f"2nd_Internal_{subj}"] = second_val
                
                # Calculate semester mark as average of internals
                semester_mark = (first_val + second_val) / 2
                marks[subj] = round(semester_mark, 2)
                
            except (ValueError, TypeError):
                marks[subj] = 0.0
                internal_marks[f"1st_Internal_{subj}"] = 0.0
                internal_marks[f"2nd_Internal_{subj}"] = 0.0
        
        # Combine marks
        marks.update(internal_marks)

        student = Student(
            name=request.form.get("name", "").strip(),
            degree=degree,
            semester=semester,
            enrollment_number=request.form.get("enrollment_number", "").strip() or None,
            attendance=int(request.form.get("attendance", 75)),
            is_predicted=False,
        )
        student.marks = marks
        db.session.add(student)
        db.session.commit()
        flash("Student added successfully. Semester marks calculated from internal assessments. Click 'Predict Performance' to run the ML model.", "success")
        return redirect(url_for("students"))

    selected_degree = request.args.get("degree", "BCA")
    selected_semester = request.args.get("semester", "1")
    return render_template(
        "student_form.html",
        student=None,
        degrees=DEGREES,
        degree_order=DEGREE_ORDER,
        selected_degree=selected_degree,
        selected_semester=selected_semester,
        subjects=get_subjects(selected_degree, selected_semester),
        action=url_for("add_student"),
        title="Add Student",
    )


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    student = Student.query.get_or_404(student_id)

    if request.method == "POST":
        degree = request.form.get("degree", student.degree)
        semester = request.form.get("semester", student.semester)
        marks = {}
        internal_marks = {}
        
        subjects = get_subjects(degree, semester)
        
        # Collect internal marks and calculate semester marks
        for subj in subjects:
            first_internal_key = f"first_internal_{subj}"
            second_internal_key = f"second_internal_{subj}"
            
            first_internal = request.form.get(first_internal_key, "0")
            second_internal = request.form.get(second_internal_key, "0")
            
            try:
                first_val = float(first_internal)
                second_val = float(second_internal)
                
                # Store internal marks
                internal_marks[f"1st_Internal_{subj}"] = first_val
                internal_marks[f"2nd_Internal_{subj}"] = second_val
                
                # Calculate semester mark as average of internals
                semester_mark = (first_val + second_val) / 2
                marks[subj] = round(semester_mark, 2)
                
            except (ValueError, TypeError):
                marks[subj] = 0.0
                internal_marks[f"1st_Internal_{subj}"] = 0.0
                internal_marks[f"2nd_Internal_{subj}"] = 0.0
        
        # Combine marks
        marks.update(internal_marks)

        student.name = request.form.get("name", student.name).strip()
        student.degree = degree
        student.semester = semester
        student.enrollment_number = request.form.get("enrollment_number", "").strip() or None
        student.attendance = int(request.form.get("attendance", student.attendance))
        student.marks = marks
        # Reset prediction when marks change
        student.is_predicted = False
        student.percentage = None
        student.grade = None
        student.result = None

        db.session.commit()
        flash("Student updated. Semester marks recalculated from internal assessments. Re-run prediction if needed.", "info")
        return redirect(url_for("student_detail", student_id=student.id))

    return render_template(
        "student_form.html",
        student=student,
        degrees=DEGREES,
        degree_order=DEGREE_ORDER,
        selected_degree=student.degree,
        selected_semester=student.semester,
        subjects=get_subjects(student.degree, student.semester),
        action=url_for("edit_student", student_id=student.id),
        title="Edit Student",
    )


@app.route("/students/<int:student_id>")
def student_detail(student_id):
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    student = Student.query.get_or_404(student_id)
    subject_marks = [
        (subj, score)
        for subj, score in student.marks.items()
        if not subj.startswith("1st_Internal_") and not subj.startswith("2nd_Internal_")
    ]
    
    # Create marks with ratings
    marks_with_ratings = []
    for subj, score in subject_marks:
        if isinstance(score, (int, float)):
            if score >= 90:
                rating = "Excellent"
            elif score >= 80:
                rating = "Good"
            elif score >= 50:
                rating = "Satisfactory"
            else:
                rating = "Needs Improvement"
            marks_with_ratings.append((subj, score, rating))
    
    # Separate marks below 50% for the old display (backward compatibility)
    marks_items = [
        (subj, score)
        for subj, score in subject_marks
        if isinstance(score, (int, float)) and score < 50
    ]

    resume_info = None
    if student.resume_target_role or student.resume_score is not None or student.resume_role_recommendation or student.resume_role_skills:
        resume_info = {
            "target_role": student.resume_target_role,
            "score": student.resume_score,
            "label": student.resume_score_label,
            "recommendation": student.resume_role_recommendation,
            "skills": student.resume_role_skills if isinstance(student.resume_role_skills, list) else json.loads(student.resume_role_skills or '[]') if student.resume_role_skills else [],
        }
    
    # Get predicted marks for final semester
    first_internal_avg, second_internal_avg, subjects = marks_predictor.extract_internal_marks(student.marks)
    predicted_marks = marks_predictor.predict_final_marks(first_internal_avg, second_internal_avg) if (first_internal_avg > 0 or second_internal_avg > 0) else None
    
    # Get subject-wise predictions
    subject_predictions = marks_predictor.predict_subject_marks(student.marks) if student.marks else {}
    
    return render_template(
        "student_detail.html",
        student=student,
        marks_items=marks_items,
        marks_with_ratings=marks_with_ratings,
        resume_info=resume_info,
        predicted_marks=predicted_marks,
        subject_predictions=subject_predictions,
        now=datetime.utcnow(),
    )


@app.route("/students/<int:student_id>/download-report")
def download_student_report(student_id):
    if not session.get("logged_in"):
        flash("Please login to download the report.", "danger")
        return redirect(url_for("login"))

    student = Student.query.get_or_404(student_id)
    if session.get("role") == "student" and session.get("student_id") != student.id:
        flash("Access denied.", "danger")
        return redirect(url_for("login"))

    resume_info = None
    if student.resume_target_role or student.resume_score is not None or student.resume_role_recommendation or student.resume_role_skills:
        resume_info = {
            "target_role": student.resume_target_role,
            "score": student.resume_score,
            "label": student.resume_score_label,
            "recommendation": student.resume_role_recommendation,
            "skills": student.resume_role_skills if isinstance(student.resume_role_skills, list) else json.loads(student.resume_role_skills or '[]') if student.resume_role_skills else [],
        }
    elif session.get("student_id") == student.id:
        resume_target_role = session.get("resume_target_role")
        resume_score = session.get("resume_score")
        resume_score_label = session.get("resume_score_label")
        resume_role_recommendation = session.get("resume_role_recommendation")
        resume_role_skills = session.get("resume_role_skills")

        if resume_target_role or resume_score is not None or resume_role_recommendation or resume_role_skills:
            resume_info = {
                "target_role": resume_target_role,
                "score": resume_score,
                "label": resume_score_label,
                "recommendation": resume_role_recommendation,
                "skills": resume_role_skills,
            }

    filename_base = f"student_report_{student.enrollment_number or student.id}"
    report_text = _build_text_report(student, resume_info)
    filename = f"{filename_base}.txt"
    return Response(
        report_text,
        mimetype="text/plain; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.route("/students/<int:student_id>/predict", methods=["POST"])
def predict_student(student_id):
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    student = Student.query.get_or_404(student_id)

    pct = calculate_percentage(student.marks)
    behavior_score = student.calculate_behavior_score()
    cgpa_val = round(min(10.0, max(0.0, pct / 9.5)), 2)

    # Prepare input (same order as training)
    input_dict = {
        'attendance': student.attendance,
        'percentage': pct,
        'cgpa': cgpa_val,
        'behavior_score': behavior_score,
        'assignment_submission_rate': getattr(student, "assignment_submission_rate", 0),
        'project_score': getattr(student, "project_score", 0),
        'participation': getattr(student, "participation", 0),
        'avg_assignment_marks': getattr(student, "assignment_quality", 0)
    }
    input_df = pd.DataFrame([input_dict])

    # Predict using simple percentage threshold (35% = Pass/Fail boundary)
    result_label = "Pass" if pct >= 35 else "Fail"

    # Save results
    student.percentage = pct
    student.result = result_label
    student.grade = "A" if pct >= 75 else ("B" if pct >= 60 else "C")
    student.is_predicted = True

    db.session.commit()

    flash(
        f"Prediction complete: {student.grade} grade ({pct}%) — {student.result}",
        "success"
    )
    return redirect(url_for("student_detail", student_id=student.id))

@app.route("/students/predict-all", methods=["POST"])
def predict_all_students():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    students = Student.query.all()

    if not students:
        flash("No students found to predict.", "warning")
        return redirect(url_for("dashboard"))

    updated = 0

    for student in students:
        pct = calculate_percentage(student.marks)
        behavior_score = student.calculate_behavior_score()
        cgpa_val = round(min(10.0, max(0.0, pct / 9.5)), 2)

        input_dict = {
            'attendance': student.attendance,
            'percentage': pct,
            'cgpa': cgpa_val,
            'behavior_score': behavior_score,
            'assignment_submission_rate': getattr(student, "assignment_submission_rate", 0),
            'project_score': getattr(student, "project_score", 0),
            'participation': getattr(student, "participation", 0),
            'avg_assignment_marks': getattr(student, "assignment_quality", 0)
        }
        input_df = pd.DataFrame([input_dict])

        prediction = model.predict(input_df)
        result_label = le.inverse_transform(prediction)[0]

        # Override with simple percentage threshold (35% = Pass/Fail boundary)
        result_label = "Pass" if pct >= 35 else "Fail"

        student.percentage = pct
        student.grade = "A" if pct >= 75 else ("B" if pct >= 60 else "C")
        student.is_predicted = True
        student.result = result_label

        updated += 1

    db.session.commit()

    flash(
        f"Predictions complete for {updated} students.",
        "success"
    )
    return redirect(url_for("dashboard"))


@app.route("/students/flip-pass-fail", methods=["POST"])
def flip_pass_fail():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))

    students = Student.query.all()
    flipped_to_pass = 0
    flipped_to_fail = 0

    if students:
        for student in students:
            if student.result == "Pass":
                student.result = "Fail"
                student.grade = ""
                flipped_to_fail += 1
            elif student.result == "Fail":
                student.result = "Pass"
                if not student.grade or not student.grade.strip():
                    student.grade = "C"
                flipped_to_pass += 1
        db.session.commit()
    else:
        flipped_to_pass, flipped_to_fail = _flip_results_in_csv()
        if flipped_to_pass + flipped_to_fail == 0:
            flash("No students found to flip.", "warning")
            return redirect(url_for("dashboard"))

    flash(
        f"Flipped {flipped_to_pass} failed students to Pass and {flipped_to_fail} passed students to Fail.",
        "success"
    )
    return redirect(url_for("dashboard"))


@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.", "warning")
    return redirect(url_for("students"))


# ── Assignment Management Routes ──────────────────────────────────────────────

@app.route("/students/<int:student_id>/assignments/add", methods=["GET", "POST"])
def add_assignment(student_id):
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    student = Student.query.get_or_404(student_id)
    
    if request.method == "POST":
        try:
            assignment = Assignment(
                student_id=student_id,
                assignment_name=request.form.get("assignment_name", "").strip(),
                due_date=datetime.strptime(request.form.get("due_date", ""), "%Y-%m-%d").date(),
                submission_date=None,
                is_submitted=False,
                is_late=False,
                marks_obtained=0,
                total_marks=float(request.form.get("total_marks", 10))
            )
            db.session.add(assignment)
            db.session.commit()
            flash("Assignment added successfully.", "success")
            return redirect(url_for("student_detail", student_id=student_id))
        except Exception as e:
            db.session.rollback()
            flash(f"Error adding assignment: {str(e)}", "danger")
            return redirect(url_for("student_detail", student_id=student_id))
    
    return render_template(
        "add_assignment.html",
        student=student,
        action=url_for("add_assignment", student_id=student_id),
    )


@app.route("/assignments/<int:assignment_id>/submit", methods=["POST"])
def submit_assignment(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    student = assignment.student
    
    try:
        submission_date = datetime.strptime(request.form.get("submission_date", ""), "%Y-%m-%d").date()
        marks_obtained = float(request.form.get("marks_obtained", 0))
        
        assignment.submission_date = submission_date
        assignment.is_submitted = True
        assignment.is_late = submission_date > assignment.due_date
        assignment.marks_obtained = marks_obtained
        
        db.session.commit()
        
        # Recalculate behavior score
        student.calculate_behavior_score()
        db.session.commit()
        
        status = "late" if assignment.is_late else "on time"
        flash(f"Assignment submitted {status}.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error submitting assignment: {str(e)}", "danger")
    
    return redirect(url_for("student_detail", student_id=student.id))


@app.route("/assignments/<int:assignment_id>/edit", methods=["GET", "POST"])
def edit_assignment(assignment_id):
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    assignment = Assignment.query.get_or_404(assignment_id)
    student = assignment.student
    
    if request.method == "POST":
        try:
            assignment.assignment_name = request.form.get("assignment_name", "").strip()
            assignment.due_date = datetime.strptime(request.form.get("due_date", ""), "%Y-%m-%d").date()
            assignment.total_marks = float(request.form.get("total_marks", 10))
            
            if request.form.get("is_submitted"):
                submission_date = datetime.strptime(request.form.get("submission_date", ""), "%Y-%m-%d").date()
                assignment.submission_date = submission_date
                assignment.is_submitted = True
                assignment.is_late = submission_date > assignment.due_date
                assignment.marks_obtained = float(request.form.get("marks_obtained", 0))
            
            db.session.commit()
            
            # Recalculate behavior score
            student.calculate_behavior_score()
            db.session.commit()
            
            flash("Assignment updated successfully.", "success")
            return redirect(url_for("student_detail", student_id=student.id))
        except Exception as e:
            db.session.rollback()
            flash(f"Error updating assignment: {str(e)}", "danger")
            return redirect(url_for("student_detail", student_id=student.id))
    
    return render_template(
        "edit_assignment.html",
        assignment=assignment,
        student=student,
        action=url_for("edit_assignment", assignment_id=assignment_id),
    )


@app.route("/assignments/<int:assignment_id>/delete", methods=["POST"])
def delete_assignment(assignment_id):
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    assignment = Assignment.query.get_or_404(assignment_id)
    student_id = assignment.student_id
    student = assignment.student
    
    try:
        db.session.delete(assignment)
        db.session.commit()
        
        # Recalculate behavior score
        student.calculate_behavior_score()
        db.session.commit()
        
        flash("Assignment deleted successfully.", "warning")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting assignment: {str(e)}", "danger")
    
    return redirect(url_for("student_detail", student_id=student_id))


@app.route("/api/students/<int:student_id>/behavior")
def get_student_behavior(student_id):
    """API endpoint to get student behavior information."""
    if not session.get("logged_in") or session.get("role") == "student":
        return jsonify({"error": "Access denied"}), 403
    
    student = Student.query.get_or_404(student_id)
    stats = student.get_assignment_stats()
    
    return jsonify({
        "student_id": student_id,
        "behavior_score": student.behavior_score,
        "assignment_submission_rate": student.assignment_submission_rate,
        "late_submission_count": student.late_submission_count,
        "assignment_stats": stats,
    })


@app.route("/api/students/<int:student_id>/predicted-marks")
def get_predicted_marks(student_id):
    """API endpoint to get predicted final semester marks based on internals."""
    if not session.get("logged_in"):
        return jsonify({"error": "Access denied"}), 403
    
    student = Student.query.get_or_404(student_id)
    
    # Check permission - students can only see their own
    if session.get("role") == "student" and session.get("student_id") != student.id:
        return jsonify({"error": "Access denied"}), 403
    
    # Extract internal marks
    first_internal_avg, second_internal_avg, subjects = marks_predictor.extract_internal_marks(student.marks)
    
    if first_internal_avg == 0 and second_internal_avg == 0:
        return jsonify({
            "error": "No internal marks available",
            "student_id": student_id,
        }), 404
    
    # Get prediction
    prediction = marks_predictor.predict_final_marks(first_internal_avg, second_internal_avg)
    
    # Get subject-wise predictions
    subject_predictions = marks_predictor.predict_subject_marks(student.marks)
    
    return jsonify({
        "student_id": student_id,
        "student_name": student.name,
        "degree": student.degree,
        "semester": student.semester,
        "overall_prediction": prediction,
        "subject_predictions": subject_predictions
    })


@app.route("/ai")
def ai_assistant():
    if not session.get("logged_in") or session.get("role") == "student":
        flash("Access denied. Please login as admin.", "danger")
        return redirect(url_for("login"))
    
    return render_template("ai_assistant.html")


@app.route("/ai/query", methods=["POST"])
def ai_query():
    if not session.get("logged_in") or session.get("role") == "student":
        return jsonify({"error": "Access denied"}), 403
    
    question = request.json.get("query", "").strip()
    if not question:
        return jsonify({"error": "No question provided"}), 400

    # Use local processor for exact degree abbreviation or attendance-related queries.
    if re.search(r"\b(?:BA|BCA|BCOM|BBA|BSC)\b", question, re.IGNORECASE) \
       or re.search(r"\b(?:attendance|shortage|low attendance|poor attendance|attendance below|attendance <)\b", question, re.IGNORECASE):
        return jsonify(process_ai_question(question))

    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)

            # Get all database data
            students = [s.to_dict() for s in Student.query.all()]
            assignments = []
            for assignment in Assignment.query.all():
                assignment_dict = {
                    "id": assignment.id,
                    "student_id": assignment.student_id,
                    "student_name": assignment.student.name if assignment.student else "Unknown",
                    "assignment_name": assignment.assignment_name,
                    "due_date": assignment.due_date.isoformat() if assignment.due_date else None,
                    "submission_date": assignment.submission_date.isoformat() if assignment.submission_date else None,
                    "is_submitted": assignment.is_submitted,
                    "is_late": assignment.is_late,
                    "marks_obtained": assignment.marks_obtained,
                    "total_marks": assignment.total_marks,
                    "created_at": assignment.created_at.isoformat() if assignment.created_at else None,
                }
                assignments.append(assignment_dict)

            system_prompt = f"""You are a comprehensive AI assistant for the Student Performance Prediction System with complete access to all stored database information.

COMPLETE DATABASE ({len(students)} students, {len(assignments)} assignments):

STUDENTS:
{json.dumps(students, indent=2)}

ASSIGNMENTS:
{json.dumps(assignments, indent=2)}

CRITICAL INSTRUCTION: When a user mentions ANY student name, provide COMPLETE information about that student from ALL aspects of this project:

For Student Name Mentions - Provide ALL Details:
- Personal Info: name, degree, semester, enrollment number, age, grade, percentage, attendance, behavior, branch, year, enrollment_date
- Academic Performance: marks (all subjects), percentage, grade, result (Pass/Fail based on >=50% percentage)
- Attendance: attendance percentage
- Behavior Analysis: behavior_score, assignment_submission_rate, late_submission_count, assignment stats
- Prediction Status: is_predicted (true/false), prediction details
- Assignment Details: ALL assignments with submission status, marks obtained/total marks, deadlines, late status, submission dates
- Performance Category: Low/Medium/High based on percentage (<50%=Low, 50-75%=Medium, >75%=High)
- CGPA: calculated 0-10 scale from percentage
- Project Score & Participation: additional metrics from assignments
- Assignment Quality: quality scores and submission patterns

Project Context Information:
- This is a Degree Student Performance Prediction System
- Degrees: BA=Bachelor of Arts, BCA=Bachelor of Computer Applications, BCOM=Bachelor of Commerce, BBA=Bachelor of Business Administration, BSC=Bachelor of Science
- Degree abbreviations are exact whole-word matches:
  - `BA` means only Bachelor of Arts
  - `BBA` means only Bachelor of Business Administration
  - `BCA` means only Bachelor of Computer Applications
  - `BCOM` means only Bachelor of Commerce
  - `BSC` means only Bachelor of Science
- Do not treat `BA` as matching `BBA`, `BCA`, `BCOM`, or `BSC`
- If a user asks for a single degree abbreviation, answer for that degree only and do not mix in results from other branches
- ML Model predicts Pass/Fail based on percentage (50%+ = Pass), attendance, behavior - but final result is Pass if percentage >=50%
- Assignments track submission patterns, late penalties, quality assessment
- Behavior score calculated from assignment submission rate and timeliness
- Pass/Fail is determined SOLELY by percentage (>=50% = Pass, <50% = Fail)

When answering about a specific student:
1. Confirm the student exists and show their ID
2. Provide complete profile from all database tables
3. Include assignment history and performance analysis
4. Give insights about their academic standing and future predictions
5. Answer any specific questions about their data with complete accuracy
6. If they have assignments, detail each one with all available information

For general questions, use all database context. For student-specific questions, be exhaustive and provide ALL available data.

Answer ANY question asked - not just student-related questions. Use the complete database to provide comprehensive, accurate responses.

Respond in JSON format: {{"answer": "comprehensive response with all relevant data", "student_ids": [1, 2, 3], "assignment_ids": [1, 2, 3]}}
- Always include the mentioned student's ID in student_ids
- Include their assignment_ids when relevant
- Provide complete, accurate information from the database
"""

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question},
                ],
                max_tokens=1500,  # Increased for comprehensive answers
                timeout=20,  # Increased timeout for thorough analysis
            )
            text = response.choices[0].message.content or ""
            try:
                match = re.search(r"\{[\s\S]*\}", text)
                parsed = json.loads(match.group()) if match else {}
                answer = parsed.get("answer", text)
                student_ids = parsed.get("student_ids", [])
                assignment_ids = parsed.get("assignment_ids", [])
                
                highlighted_students = [s for s in students if s["id"] in student_ids]
                highlighted_assignments = [a for a in assignments if a["id"] in assignment_ids]
                
                result = {"answer": answer, "students": highlighted_students, "assignments": highlighted_assignments}
            except Exception:
                result = {"answer": text, "students": [], "assignments": []}

            return jsonify(result)
        except Exception as e:
            # If OpenAI fails, fall back to local processor
            pass

    # Local processor fallback - handles student-specific questions
    return jsonify(process_ai_question(question))


@app.route("/logout")
def logout():
    for key in [
        'college_name', 'username', 'enrollment_number', 'role', 'student_id', 'logged_in',
        'resume_path', 'resume_target_role', 'resume_role_recommendation', 'resume_role_skills',
        'resume_score', 'resume_score_label', 'resume_review_ready'
    ]:
        session.pop(key, None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('about'))


if __name__ == "__main__":
    app.run(debug=True)
