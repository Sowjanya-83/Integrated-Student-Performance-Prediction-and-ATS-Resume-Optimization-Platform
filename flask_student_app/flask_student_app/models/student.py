import json
from datetime import datetime, timezone
from models import db


class Assignment(db.Model):
    __tablename__ = "assignments"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    assignment_name = db.Column(db.String(200), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    submission_date = db.Column(db.Date, nullable=True)
    is_submitted = db.Column(db.Boolean, nullable=False, default=False)
    is_late = db.Column(db.Boolean, nullable=False, default=False)
    marks_obtained = db.Column(db.Float, nullable=True, default=0)
    total_marks = db.Column(db.Float, nullable=False, default=10)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    student = db.relationship('Student', back_populates='assignments')

    def __repr__(self):
        return f"<Assignment {self.assignment_name} - Student {self.student_id}>"

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "assignment_name": self.assignment_name,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "submission_date": self.submission_date.isoformat() if self.submission_date else None,
            "is_submitted": self.is_submitted,
            "is_late": self.is_late,
            "marks_obtained": self.marks_obtained,
            "total_marks": self.total_marks,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    degree = db.Column(db.String(10), nullable=False)
    semester = db.Column(db.String(5), nullable=False)
    enrollment_number = db.Column(db.String(100), nullable=True)
    password = db.Column(db.String(255), nullable=True)  # For student login
    _marks = db.Column("marks", db.Text, nullable=False, default="{}")
    attendance = db.Column(db.Integer, nullable=False)
    percentage = db.Column(db.Float, nullable=True)
    grade = db.Column(db.String(5), nullable=True)
    result = db.Column(db.String(10), nullable=True)
    is_predicted = db.Column(db.Boolean, nullable=False, default=False)
    behavior_score = db.Column(db.Float, nullable=False, default=75)
    assignment_submission_rate = db.Column(db.Float, nullable=False, default=100)
    late_submission_count = db.Column(db.Integer, nullable=False, default=0)
    late_submissions = db.Column(db.Integer, nullable=False, default=0)
    project_score = db.Column(db.Float, nullable=False, default=0)
    participation = db.Column(db.Float, nullable=False, default=75)
    assignment_quality = db.Column(db.Float, nullable=False, default=0)
    resume_target_role = db.Column(db.String(100), nullable=True)
    resume_score = db.Column(db.Float, nullable=True)
    resume_score_label = db.Column(db.String(50), nullable=True)
    resume_role_recommendation = db.Column(db.Text, nullable=True)
    _resume_role_skills = db.Column("resume_role_skills", db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    
    assignments = db.relationship('Assignment', back_populates='student', cascade='all, delete-orphan')

    @property
    def resume_role_skills(self):
        if not self._resume_role_skills:
            return []
        try:
            return json.loads(self._resume_role_skills)
        except (ValueError, TypeError):
            return [s.strip() for s in str(self._resume_role_skills).split(',') if s.strip()]

    @resume_role_skills.setter
    def resume_role_skills(self, value):
        if value is None:
            self._resume_role_skills = None
        elif isinstance(value, (list, tuple)):
            self._resume_role_skills = json.dumps(value)
        else:
            self._resume_role_skills = json.dumps([value])


    @property
    def marks(self):
        return json.loads(self._marks or "{}")

    @marks.setter
    def marks(self, value):
        self._marks = json.dumps(value)

    @property
    def cgpa(self):
        """Return CGPA on a 0-10 scale derived from percentage."""
        if self.percentage is None:
            return None
        return round(min(10.0, max(0.0, self.percentage / 9.5)), 2)

    @property
    def performance_category(self):
        """Categorize performance as Low, Medium, or High."""
        if self.percentage is None:
            return None
        if self.percentage >= 75:
            return "High"
        if self.percentage >= 50:
            return "Medium"
        return "Low"

    def calculate_behavior_score(self):
        """
        Calculate behavior score based on:
        - Assignment submission rate: 60% weight
        - On-time submissions: 40% weight
        Score ranges from 0-100
        """
        if not self.assignments:
            return 75  # Default score if no assignments
        
        total_assignments = len(self.assignments)
        submitted = sum(1 for a in self.assignments if a.is_submitted)
        on_time = sum(1 for a in self.assignments if a.is_submitted and not a.is_late)
        
        submission_rate = (submitted / total_assignments * 100) if total_assignments > 0 else 100
        on_time_rate = (on_time / submitted * 100) if submitted > 0 else 100
        
        behavior_score = (submission_rate * 0.6) + (on_time_rate * 0.4)
        self.behavior_score = round(min(100, max(0, behavior_score)), 2)
        self.assignment_submission_rate = round(submission_rate, 2)
        self.late_submission_count = total_assignments - on_time
        
        return self.behavior_score

    def get_assignment_stats(self):
        """Get detailed assignment statistics."""
        if not self.assignments:
            return {
                "total": 0,
                "submitted": 0,
                "pending": 0,
                "on_time": 0,
                "late": 0,
                "avg_marks": 0,
            }
        
        submitted = [a for a in self.assignments if a.is_submitted]
        on_time = [a for a in self.assignments if a.is_submitted and not a.is_late]
        late = [a for a in self.assignments if a.is_late]
        
        avg_marks = 0
        if submitted:
            total_marks_obtained = sum(a.marks_obtained or 0 for a in submitted)
            total_marks = sum(a.total_marks for a in submitted)
            avg_marks = round((total_marks_obtained / total_marks * 100), 2) if total_marks > 0 else 0
        
        return {
            "total": len(self.assignments),
            "submitted": len(submitted),
            "pending": len(self.assignments) - len(submitted),
            "on_time": len(on_time),
            "late": len(late),
            "avg_marks": avg_marks,
        }

    @property
    def year(self):
        try:
            sem = int(str(self.semester).strip())
        except (ValueError, TypeError):
            return None
        if sem in (1, 2):
            return 1
        if sem in (3, 4):
            return 2
        if sem in (5, 6):
            return 3
        return None

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "degree": self.degree,
            "branch": self.degree,
            "semester": self.semester,
            "year": self.year,
            "enrollment_number": self.enrollment_number,
            "marks": self.marks,
            "attendance": self.attendance,
            "percentage": self.percentage,
            "cgpa": self.cgpa,
            "performance_category": self.performance_category,
            "grade": self.grade,
            "result": self.result,
            "is_predicted": self.is_predicted,
            "behavior_score": self.behavior_score,
            "assignment_submission_rate": self.assignment_submission_rate,
            "late_submission_count": self.late_submission_count,
            "late_submissions": self.late_submissions,
            "project_score": self.project_score,
            "participation": self.participation,
            "assignment_quality": self.assignment_quality,
            "assignments": [a.to_dict() for a in self.assignments],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Admin(db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    username = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self):
        return f"<Admin {self.username}>"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "username": self.username,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
