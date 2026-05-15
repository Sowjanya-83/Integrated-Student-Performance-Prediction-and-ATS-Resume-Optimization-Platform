"""
Local AI processor for answering questions about students.
No API key required — works entirely with database queries.
"""

import re
from models.student import Student
from degrees import DEGREES, DEGREE_ORDER


class LocalAIProcessor:
    """Process natural language questions about students."""

    def __init__(self):
        self.degrees = DEGREES
        self.degree_abbr = list(DEGREES.keys())

    def process_question(self, question):
        """
        Process a question and return answer + relevant student IDs + recommendations.
        Returns: {"answer": str, "student_ids": list, "recommendations": dict}
        """
        q_lower = question.lower()
        students = Student.query.all()
        all_recommendations = {}

        degree_matches = [deg_abbr for deg_abbr in self.degree_abbr
                          if re.search(rf"\b{deg_abbr.lower()}\b", q_lower)
                          or DEGREES[deg_abbr]['fullName'].lower() in q_lower]
        degree_queries = degree_matches
        degree_query = degree_matches[0] if degree_matches else None
        semesters = self._extract_semesters(q_lower)

        if not semesters and any(x in q_lower for x in ["all sem", "all semester", "all semesters", "every sem", "every semester", "every semesters", "all sems", "all semester students"]):
            semesters = list(range(1, 7))

        wants_top = any(x in q_lower for x in ["top performer", "topper", "best student", "highest score", "top grade", "top performers", "top students"])
        wants_failed = any(x in q_lower for x in ["fail", "failed", "who failed", "failed student", "failing", "not passed", "who is failed", "who is fail", "show failed", "show fail", "failed students", "list failed", "failed in"])

        def get_degree_students(deg, sem=None):
            students_list = [s for s in students if s.degree == deg and s.is_predicted]
            if sem is not None:
                students_list = [s for s in students_list if str(s.semester) == str(sem)]
            return students_list

        def get_students(deg=None, sem=None):
            students_list = [s for s in students if s.is_predicted]
            if deg is not None:
                students_list = [s for s in students_list if s.degree == deg]
            if sem is not None:
                students_list = [s for s in students_list if str(s.semester) == str(sem)]
            return students_list

        def get_degree_name(deg):
            return DEGREES.get(deg, {}).get('fullName', deg)

        # Combined top and failed queries
        if wants_top and wants_failed:
            answers = []
            ids = []
            top_count = 3
            if "top performers" not in q_lower:
                top_count = 1

            if degree_queries and semesters:
                for deg in degree_queries:
                    for sem in semesters:
                        deg_students = get_degree_students(deg, sem)
                        if deg_students:
                            deg_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                            top = deg_students[:top_count]
                            names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                            answers.append(f"Top performers in {get_degree_name(deg)} sem {sem}: {names}")
                            ids.extend([s.id for s in top])
                        failed = [s for s in get_degree_students(deg, sem) if s.result == "Fail"]
                        if failed:
                            answer_text, failed_ids, recs = self._format_failed_students_with_recommendations(failed)
                            answers.append(f"Failed students in {get_degree_name(deg)} sem {sem}:\n{answer_text}")
                            ids.extend(failed_ids)
                            all_recommendations.update(recs)
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids, "recommendations": all_recommendations}

            if degree_queries:
                for deg in degree_queries:
                    deg_students = get_degree_students(deg)
                    if deg_students:
                        deg_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                        top = deg_students[:top_count]
                        names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                        answers.append(f"Top performers in {get_degree_name(deg)}: {names}")
                        ids.extend([s.id for s in top])
                    failed = [s for s in get_degree_students(deg) if s.result == "Fail"]
                    if failed:
                        names = ", ".join([f"{s.name} ({s.percentage}%)" for s in failed])
                        answers.append(f"Failed students in {get_degree_name(deg)}: {names}")
                        ids.extend([s.id for s in failed])
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids}

            if semesters:
                for sem in semesters:
                    sem_students = get_students(sem=sem)
                    if sem_students:
                        sem_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                        top = sem_students[:top_count]
                        names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                        answers.append(f"Top performers in semester {sem}: {names}")
                        ids.extend([s.id for s in top])
                    failed = [s for s in get_students(sem=sem) if s.result == "Fail"]
                    if failed:
                        names = ", ".join([f"{s.name} ({s.percentage}%)" for s in failed])
                        answers.append(f"Failed students in semester {sem}: {names}")
                        ids.extend([s.id for s in failed])
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids}

            predicted = [s for s in students if s.is_predicted and s.percentage is not None]
            if predicted:
                predicted.sort(key=lambda s: s.percentage, reverse=True)
                top = predicted[:top_count]
                names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                answers.append(f"Top performers: {names}")
            failed = [s for s in students if s.is_predicted and s.result == "Fail"]
            if failed:
                answer_text, failed_ids, recs = self._format_failed_students_with_recommendations(failed)
                answers.append(f"Failed students:\n{answer_text}")
                ids.extend(failed_ids)
                all_recommendations.update(recs)
            if answers:
                return {"answer": "\n".join(answers), "student_ids": ids, "recommendations": all_recommendations}

        # Top performers
        if wants_top:
            top_count = 3
            if "top performers" not in q_lower:
                top_count = 1

            if degree_queries and semesters:
                answers = []
                ids = []
                for deg in degree_queries:
                    deg_found = False
                    for sem in semesters:
                        deg_students = get_degree_students(deg, sem)
                        if deg_students:
                            deg_found = True
                            deg_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                            top = deg_students[:top_count]
                            names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                            answers.append(f"Top performers in {get_degree_name(deg)} sem {sem}: {names}")
                            ids.extend([s.id for s in top])
                    if not deg_found:
                        answers.append(f"No predicted students found in {get_degree_name(deg)} for the requested semesters.")
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids}

            if degree_queries:
                answers = []
                ids = []
                for deg in degree_queries:
                    deg_students = get_degree_students(deg)
                    if deg_students:
                        deg_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                        top = deg_students[:top_count]
                        names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                        answers.append(f"Top performers in {get_degree_name(deg)}: {names}")
                        ids.extend([s.id for s in top])
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids}

            if semesters:
                answers = []
                ids = []
                for sem in semesters:
                    sem_students = get_students(sem=sem)
                    if sem_students:
                        sem_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                        top = sem_students[:top_count]
                        names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                        answers.append(f"Top performers in semester {sem}: {names}")
                        ids.extend([s.id for s in top])
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids}

            if any(x in q_lower for x in ["all branches", "all degrees", "each branch", "every branch", "all programs"]):
                branch_answers = []
                branch_ids = []
                for deg_abbr in self.degree_abbr:
                    deg_students = get_degree_students(deg_abbr)
                    if not deg_students:
                        branch_answers.append(f"{get_degree_name(deg_abbr)}: no predicted students")
                        continue
                    deg_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                    top = deg_students[:3]
                    names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                    branch_answers.append(f"{get_degree_name(deg_abbr)} top performers: {names}")
                    branch_ids.extend([s.id for s in top])
                return {"answer": "\n".join(branch_answers), "student_ids": branch_ids}

            predicted = [s for s in students if s.is_predicted and s.percentage is not None]
            if predicted:
                predicted.sort(key=lambda s: s.percentage, reverse=True)
                top = predicted[:3]
                names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                return {
                    "answer": f"Top performers: {names}",
                    "student_ids": [s.id for s in top]
                }
            return {"answer": "No predicted students yet.", "student_ids": []}

        # Failed students
        if ("who" in q_lower and "fail" in q_lower) or any(x in q_lower for x in ["who failed", "failed student", "failing", "not passed", "who is failed", "who is fail", "show failed", "show fail", "failed students", "list failed", "failed in"]):
            if degree_queries and semesters:
                answers = []
                ids = []
                for deg in degree_queries:
                    deg_failed = False
                    for sem in semesters:
                        failed = [s for s in get_students(deg=deg, sem=sem) if s.result == "Fail"]
                        if failed:
                            deg_failed = True
                            answer_text, failed_ids, recs = self._format_failed_students_with_recommendations(failed)
                            answers.append(f"Failed students in {get_degree_name(deg)} sem {sem}:\n{answer_text}")
                            ids.extend(failed_ids)
                            all_recommendations.update(recs)
                    if not deg_failed:
                        answers.append(f"No failed students in {get_degree_name(deg)} for the requested semesters.")
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids, "recommendations": all_recommendations}

            if degree_queries:
                answers = []
                ids = []
                for deg in degree_queries:
                    failed = [s for s in get_degree_students(deg) if s.result == "Fail"]
                    if failed:
                        answer_text, failed_ids, recs = self._format_failed_students_with_recommendations(failed)
                        answers.append(f"Failed students in {get_degree_name(deg)}:\n{answer_text}")
                        ids.extend(failed_ids)
                        all_recommendations.update(recs)
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids, "recommendations": all_recommendations}

            if semesters:
                answers = []
                ids = []
                for sem in semesters:
                    failed = [s for s in get_students(sem=sem) if s.result == "Fail"]
                    if failed:
                        answer_text, failed_ids, recs = self._format_failed_students_with_recommendations(failed)
                        answers.append(f"Failed students in semester {sem}:\n{answer_text}")
                        ids.extend(failed_ids)
                        all_recommendations.update(recs)
                if answers:
                    return {"answer": "\n".join(answers), "student_ids": ids, "recommendations": all_recommendations}

            failed = [s for s in students if s.is_predicted and s.result == "Fail"]
            if failed:
                answer, ids, recs = self._format_failed_students_with_recommendations(failed)
                answer = f"Students who failed:\n{answer}"
                all_recommendations.update(recs)
                return {"answer": answer, "student_ids": ids, "recommendations": all_recommendations}
            return {"answer": "No failed students.", "student_ids": [], "recommendations": {}}

        # Passed students
        if any(x in q_lower for x in ["who passed", "passed student", "success", "passed"]) and "failed" not in q_lower:
            if degree_query:
                passed = [s for s in get_degree_students(degree_query) if s.result == "Pass"]
                if passed:
                    names = ", ".join([f"{s.name} ({s.percentage}%)" for s in passed])
                    return {"answer": f"Passed students in {get_degree_name(degree_query)}: {names}", "student_ids": [s.id for s in passed]}
                return {"answer": f"No passed students in {get_degree_name(degree_query)}.", "student_ids": []}

            passed = [s for s in students if s.is_predicted and s.result == "Pass"]
            if passed:
                names = ", ".join([f"{s.name} ({s.percentage}%)" for s in passed])
                return {"answer": f"Students who passed: {names}", "student_ids": [s.id for s in passed]}
            return {"answer": "No passed students.", "student_ids": []}

        # Degree-wise performance
        if degree_query and any(x in q_lower for x in ["grade", "what grade"]):
            answer = self._answer_grade_query(students, q_lower, degree_query)
            if answer:
                return answer

        # Low attendance
        if any(x in q_lower for x in ["low attendance", "attendance below", "attendance < ", "poor attendance", "attendance shortage", "shortage"]):
            default_threshold = 80 if "shortage" in q_lower else 75
            threshold = self._extract_number(q_lower, default_threshold)
            if degree_queries:
                answers = []
                ids = []
                for deg in degree_queries:
                    deg_students = [s for s in students if s.attendance < threshold and s.degree == deg]
                    deg_full = get_degree_name(deg)
                    if deg_students:
                        names = ", ".join([f"{s.name} ({s.attendance}%)" for s in deg_students])
                        answers.append(f"Students in {deg_full} with attendance below {threshold}%: {names}")
                        ids.extend([s.id for s in deg_students])
                    else:
                        answers.append(f"No students in {deg_full} have attendance below {threshold}%.")
                return {"answer": "\n".join(answers), "student_ids": ids}

            low_att = [s for s in students if s.attendance < threshold]
            if low_att:
                names = ", ".join([f"{s.name} ({s.attendance}%)" for s in low_att])
                answer = f"Students with attendance below {threshold}%: {names}"
                return {"answer": answer, "student_ids": [s.id for s in low_att]}
            return {"answer": f"No students with attendance below {threshold}%.", "student_ids": []}

        for deg_abbr in self.degree_abbr:
            deg_pattern = rf"\b{deg_abbr.lower()}\b|{DEGREES[deg_abbr]['fullName'].lower()}"
            if re.search(deg_pattern, q_lower):
                deg_students = [s for s in students if s.degree == deg_abbr and s.is_predicted]
                if deg_students:
                    avg_pct = sum(s.percentage for s in deg_students if s.percentage) / len([s for s in deg_students if s.percentage])
                    passed = len([s for s in deg_students if s.result == "Pass"])
                    failed = len([s for s in deg_students if s.result == "Fail"])
                    deg_full = DEGREES[deg_abbr]["fullName"]

                    if any(x in q_lower for x in ["failed", "fail"]):
                        failed_deg = [s for s in deg_students if s.result == "Fail"]
                        if failed_deg:
                            answer_text, failed_ids, recs = self._format_failed_students_with_recommendations(failed_deg)
                            return {
                                "answer": f"Failed {deg_full} students:\n{answer_text}",
                                "student_ids": failed_ids,
                                "recommendations": recs
                            }
                        return {"answer": f"No failed {deg_full} students.", "student_ids": [], "recommendations": {}}

                    if any(x in q_lower for x in ["top performer", "best student", "highest score", "top grade"]):
                        top_count = 3
                        if "top performers" not in q_lower:
                            top_count = 1
                        deg_students.sort(key=lambda s: s.percentage or 0, reverse=True)
                        top = deg_students[:top_count]
                        names = ", ".join([f"{s.name} ({s.percentage}%)" for s in top])
                        return {
                            "answer": f"Top performers in {deg_full}: {names}",
                            "student_ids": [s.id for s in top]
                        }

                    answer = f"{deg_full} - {len(deg_students)} students predicted. Average: {avg_pct:.1f}%, Passed: {passed}, Failed: {failed}"
                    return {"answer": answer, "student_ids": [s.id for s in deg_students]}

        # High attendance
        if any(x in q_lower for x in ["high attendance", "good attendance", "attendance above", "attendance > "]):
            threshold = self._extract_number(q_lower, 80)
            high_att = [s for s in students if s.attendance >= threshold]
            if high_att:
                names = ", ".join([f"{s.name} ({s.attendance}%)" for s in high_att])
                return {"answer": f"Students with attendance {threshold}% or above: {names}", "student_ids": [s.id for s in high_att]}
            return {"answer": f"No students with attendance {threshold}% or above.", "student_ids": []}

        # Average score / performance
        if any(x in q_lower for x in ["average score", "average percentage", "avg score", "avg performance", "average"]):
            predicted = [s for s in students if s.is_predicted and s.percentage]
            if predicted:
                avg = sum(s.percentage for s in predicted) / len(predicted)
                return {"answer": f"Average performance across all predicted students: {avg:.1f}%", "student_ids": []}
            return {"answer": "No predicted students yet.", "student_ids": []}

        # Count queries
        if any(x in q_lower for x in ["how many", "count", "total number", "total students"]):
            predicted_count = len([s for s in students if s.is_predicted])
            passed_count = len([s for s in students if s.is_predicted and s.result == "Pass"])
            failed_count = len([s for s in students if s.is_predicted and s.result == "Fail"])
            
            answer = f"Total students: {len(students)}, Predicted: {predicted_count}, Passed: {passed_count}, Failed: {failed_count}"
            return {"answer": answer, "student_ids": []}

        # Behavior score queries
        if any(x in q_lower for x in ["behavior", "conduct", "submission rate"]):
            answer = self._answer_behavior_query(students, q_lower)
            if answer:
                return answer

        # Grade queries
        if any(x in q_lower for x in ["grade", "what grade"]):
            target_students = students
            if degree_query:
                target_students = [s for s in students if s.degree == degree_query]
            answer = self._answer_grade_query(target_students, q_lower, degree_query)
            if answer:
                return answer

        # Semester queries
        if any(x in q_lower for x in ["semester", "sem "]):
            answer = self._answer_semester_query(students, q_lower)
            if answer:
                return answer

        # Student by name - Pattern matching (student/about/for/show keywords)
        name_match = re.search(r"(?:student |about |for |show )([a-zA-Z\s]+?)(?:\?|$)", q_lower)
        if name_match:
            search_name = name_match.group(1).strip()
            found = [s for s in students if search_name.lower() in s.name.lower()]
            if found:
                return self._format_student_details(found)
            else:
                return {"answer": f"❌ Student '{search_name}' not found in the database.", "student_ids": []}

        # Student by name - Flexible search (any query that might be a student name)
        query_words = q_lower.split()
        found_by_words = []
        for student in students:
            student_name_lower = student.name.lower()
            if any(word in student_name_lower for word in query_words if len(word) > 2):
                found_by_words.append(student)
            elif student_name_lower.startswith(' '.join(query_words)) or student_name_lower.endswith(' '.join(query_words)):
                found_by_words.append(student)
        
        if found_by_words:
            # Remove duplicates
            unique_students = []
            seen_ids = set()
            for s in found_by_words:
                if s.id not in seen_ids:
                    unique_students.append(s)
                    seen_ids.add(s.id)
            return self._format_student_details(unique_students)

        # Generic answer - analyze the question and provide best response
        return self._generate_generic_answer(question, students)

    def _extract_number(self, text, default=75):
        """Extract a number from text, default if not found."""
        match = re.search(r'\d+', text)
        return int(match.group()) if match else default

    def _generate_recommendations(self, student):
        """
        Generate personalized recommendations for a failed student based on their performance.
        Returns a list of recommendation strings.
        """
        recommendations = []
        pct = student.percentage or 0
        att = student.attendance or 0
        behavior = student.behavior_score or 0
        
        # Calculate gap to pass (50% threshold)
        gap = 50 - pct
        
        # Performance-based recommendations
        if pct < 30:
            recommendations.append("🔴 Critical: Score is significantly below passing. Immediate remedial classes recommended.")
            recommendations.append("📚 Consider one-on-one tutoring sessions to address fundamental knowledge gaps.")
        elif pct < 40:
            recommendations.append("🟠 Score significantly below passing. Focus on understanding core concepts.")
            recommendations.append("📖 Increase study hours and practice more problems daily.")
        else:
            recommendations.append("🟡 Close to passing threshold. Targeted revision of weak topics needed.")
        
        # Attendance-based recommendations
        if att < 60:
            recommendations.append("📝 Very low attendance. Regular class attendance is crucial - aim for 75%+.")
        elif att < 75:
            recommendations.append("📝 Attendance needs improvement. Aim for at least 75% to enhance learning.")
        
        # Behavior/submission-based recommendations
        if behavior < 50:
            recommendations.append("📋 Very low assignment submission rate. Submit all assignments on time.")
            recommendations.append("⏰ Set reminders for assignment deadlines to avoid late submissions.")
        elif behavior < 70:
            recommendations.append("📋 Improve assignment submission rate. Late submissions affect grades.")
        
        # Specific subject recommendations based on marks
        if student.marks:
            weak_subjects = []
            for subj, mark in student.marks.items():
                if mark is not None and mark < 40:
                    weak_subjects.append(f"{subj} ({mark}%)")
            
            if weak_subjects:
                recommendations.append(f"📌 Focus on these weak subjects: {', '.join(weak_subjects)}")
        
        # General study tips
        if gap > 15:
            recommendations.append("💪 Create a structured study plan: 2-3 hours daily focused study.")
            recommendations.append("👥 Consider forming study groups with peers for better understanding.")
        
        recommendations.append("🎯 Goal: Score 50%+ to pass. Current gap: {:.1f}%".format(gap))
        
        return recommendations

    def _format_failed_students_with_recommendations(self, failed_students):
        """
        Format failed students list with their names, percentages, and personalized recommendations.
        Returns: (answer_text, student_ids, recommendations_dict)
        """
        if not failed_students:
            return "No failed students.", [], {}
        
        lines = []
        ids = []
        recommendations_dict = {}
        
        for s in failed_students:
            ids.append(s.id)
            recs = self._generate_recommendations(s)
            recommendations_dict[s.id] = {
                "student_id": s.id,
                "student_name": s.name,
                "percentage": s.percentage,
                "recommendations": recs
            }
            names_only = ", ".join([f"{s.name} ({s.percentage}%)" for s in failed_students])
            lines.append(f"• {s.name} ({s.percentage}%)")
        
        return "\n".join(lines), ids, recommendations_dict

    def _extract_semesters(self, text):
        """Extract semester numbers from text like 'sem 2', '2nd sem', or 'semester 3'."""
        semesters = set()

        # Explicit semester references
        for match in re.findall(r"\b([1-6])(?:st|nd|rd|th)?\s*(?:semester|sem)\b", text):
            semesters.add(int(match))
        for match in re.findall(r"\b(?:semester|sem)\s*([1-6])\b", text):
            semesters.add(int(match))

        # If the text mentions semesters, also capture any listed ordinals like '1st,2nd,3rd,4th'
        # and numeric lists like '1 2 3 4 5 6 semester'.
        if re.search(r"\b(?:semester|sem)\b", text):
            for match in re.findall(r"\b([1-6])(?:st|nd|rd|th)?\b", text):
                semesters.add(int(match))

        return sorted(semesters)

    def _answer_behavior_query(self, students, q_lower):
        """Answer queries about behavior scores."""
        if "good behavior" in q_lower or "high behavior" in q_lower:
            good_behavior = [s for s in students if s.behavior_score >= 80]
            if good_behavior:
                names = ", ".join([f"{s.name} ({s.behavior_score}%)" for s in sorted(good_behavior, key=lambda x: x.behavior_score, reverse=True)[:5]])
                return {"answer": f"Students with good behavior (≥80%): {names}", "student_ids": [s.id for s in good_behavior]}
            return None
        
        if "low behavior" in q_lower or "poor behavior" in q_lower:
            low_behavior = [s for s in students if s.behavior_score < 60]
            if low_behavior:
                names = ", ".join([f"{s.name} ({s.behavior_score}%)" for s in sorted(low_behavior, key=lambda x: x.behavior_score)])
                return {"answer": f"Students with low behavior (<60%): {names}", "student_ids": [s.id for s in low_behavior]}
            return None
        
        if "submission rate" in q_lower:
            avg_rate = sum(s.assignment_submission_rate for s in students) / len(students) if students else 0
            return {"answer": f"Average assignment submission rate: {avg_rate:.1f}%", "student_ids": []}
        
        return None

    def _answer_grade_query(self, students, q_lower, degree_query=None):
        """Answer queries about grades."""
        if degree_query:
            students = [s for s in students if s.degree == degree_query]

        predicted = [s for s in students if s.is_predicted and s.grade]
        if not predicted:
            return None
        
        # Grade distribution first
        if "distribution" in q_lower or "all grade" in q_lower or "grade breakdown" in q_lower:
            grade_dist = {}
            for s in predicted:
                grade_dist[s.grade] = grade_dist.get(s.grade, 0) + 1
            
            dist_text = ", ".join([f"{g}: {c}" for g, c in sorted(grade_dist.items())])
            if degree_query:
                return {"answer": f"Grade distribution for {degree_query}: {dist_text}", "student_ids": []}
            return {"answer": f"Grade distribution: {dist_text}", "student_ids": []}
        
        # Extract grade from query
        grade_match = re.search(r"(?:grade\s+)?([A-F])", q_lower.upper())
        if grade_match:
            target_grade = grade_match.group(1)
            grade_students = [s for s in predicted if s.grade == target_grade]
            if grade_students:
                names = ", ".join([f"{s.name} ({s.percentage}%)" for s in grade_students])
                if degree_query:
                    return {"answer": f"Students with grade {target_grade} in {degree_query}: {names}", "student_ids": [s.id for s in grade_students]}
                return {"answer": f"Students with grade {target_grade}: {names}", "student_ids": [s.id for s in grade_students]}
            if degree_query:
                return {"answer": f"No students with grade {target_grade} in {degree_query}.", "student_ids": []}
            return {"answer": f"No students with grade {target_grade}.", "student_ids": []}
        
        return None

    def _answer_semester_query(self, students, q_lower):
        """Answer queries about semesters."""
        # Extract semester number
        sem_match = re.search(r"semester\s+(\d+)|sem\s+(\d+)", q_lower)
        if sem_match:
            semester = sem_match.group(1) or sem_match.group(2)
            sem_students = [s for s in students if s.semester == semester]
            if sem_students:
                avg_att = sum(s.attendance for s in sem_students) / len(sem_students)
                predicted_count = len([s for s in sem_students if s.is_predicted])
                answer = f"Semester {semester}: {len(sem_students)} students, Average attendance: {avg_att:.1f}%, Predicted: {predicted_count}"
                return {"answer": answer, "student_ids": [s.id for s in sem_students]}
        
        return None

    def _generate_generic_answer(self, question, students):
        """Generate an answer for any question by analyzing available data."""
        q_lower = question.lower()
        
        # Check if this is a plain name search (1-3 words without special keywords)
        query_words = q_lower.split()
        query_keywords = {"top", "best", "highest", "failed", "average", "how", "many", "total", "count", 
                         "statistics", "stats", "grade", "semester", "attendance", "behavior", "passed", 
                         "all", "any", "performance", "predict", "degree", "class", "what", "when", 
                         "where", "why", "show", "tell", "about", "student", "for", "is"}
        
        # If none of the query words are in known keywords AND query is short (1-3 words)
        if len(query_words) <= 3 and not any(w in query_keywords for w in query_words):
            # This might be a student name search
            search_term = " ".join(query_words)
            found = [s for s in students if search_term.lower() in s.name.lower() or 
                     any(word in s.name.lower() for word in query_words if len(word) > 2)]
            if not found and len(search_term) > 1:
                # Looks like a name but not found
                return {"answer": f"❌ Student '{search_term}' not found in the database.", "student_ids": []}
        
        # Check if this might be a student name search that failed (with explicit keywords)
        if any(x in q_lower for x in ["who is", "tell me about", "details of", "info about", "give details", "show"]):
            words = q_lower.split()
            stop_words = {"who", "is", "tell", "me", "about", "details", "of", "info", "give", "show"}
            potential_name_words = [w for w in words if w not in stop_words and len(w) > 2]
            
            if potential_name_words:
                search_term = " ".join(potential_name_words)
                found = [s for s in students if search_term.lower() in s.name.lower()]
                if not found:
                    return {"answer": f"❌ Student '{search_term}' not found in the database.", "student_ids": []}
        
        # If it mentions a specific number, try to find students matching criteria
        if any(char.isdigit() for char in q_lower):
            number = self._extract_number(q_lower)
            
            # Could be looking for students with specific percentage/attendance/score
            if "percent" in q_lower or "score" in q_lower or "%"  in q_lower:
                predicted = [s for s in students if s.is_predicted and s.percentage == number]
                if predicted:
                    names = ", ".join([s.name for s in predicted])
                    return {"answer": f"Students with {number}% score: {names}", "student_ids": [s.id for s in predicted]}
                if "percent" in q_lower or "score" in q_lower:
                    return {"answer": f"❌ No students found with {number}% score.", "student_ids": []}
            
            if "attendance" in q_lower:
                matching = [s for s in students if s.attendance == number]
                if matching:
                    names = ", ".join([s.name for s in matching])
                    return {"answer": f"Students with {number}% attendance: {names}", "student_ids": [s.id for s in matching]}
                return {"answer": f"❌ No students found with {number}% attendance.", "student_ids": []}
        
        # General statistical overview
        if any(x in q_lower for x in ["statistics", "stats", "summary", "overview"]):
            predicted = [s for s in students if s.is_predicted]
            if predicted:
                avg_pct = sum(s.percentage for s in predicted if s.percentage) / len([s for s in predicted if s.percentage])
                avg_att = sum(s.attendance for s in students) / len(students) if students else 0
                avg_behavior = sum(s.behavior_score for s in predicted) / len(predicted)
                passed = len([s for s in predicted if s.result == "Pass"])
                
                answer = (f"📊 System Overview:\n"
                          f"   Total Students: {len(students)}\n"
                          f"   Predicted: {len(predicted)}\n"
                          f"   Average Score: {avg_pct:.1f}%\n"
                          f"   Average Attendance: {avg_att:.1f}%\n"
                          f"   Average Behavior: {avg_behavior:.1f}%\n"
                          f"   Passed: {passed}/{len(predicted)}")
                return {"answer": answer, "student_ids": []}
        
        # Fallback - generic help prompt for unmatched queries
        answer = "I didn't understand that question. Please ask about student grades, attendance, performance, semester results, or a specific student."
        return {"answer": answer, "student_ids": []}

    def _format_student_details(self, students):
        """Format detailed information about students."""
        if not students:
            return {"answer": "❌ Student not found in the database.", "student_ids": []}
        
        details_list = []
        for s in students:
            details = f"\n📌 {s.name}"
            details += f"\n   Degree: {s.degree}"
            details += f"\n   Semester: {s.semester}"
            if s.enrollment_number:
                details += f"\n   Enrollment: {s.enrollment_number}"
            details += f"\n   Attendance: {s.attendance}%"
            
            if s.is_predicted:
                details += f"\n   Status: ✓ Predicted"
                details += f"\n   Score: {s.percentage}%"
                details += f"\n   Grade: {s.grade}"
                details += f"\n   Result: {s.result}"
                details += f"\n   Behavior Score: {s.behavior_score}%"
            else:
                details += f"\n   Status: ⏳ Prediction Pending"
            
            details_list.append(details)
        
        answer = "Student Details:" + "".join(details_list)
        return {"answer": answer, "student_ids": [s.id for s in students]}

    def get_student_dicts(self, student_ids):
        """Get student dictionaries for given IDs."""
        if not student_ids:
            return []
        students = Student.query.filter(Student.id.in_(student_ids)).all()
        return [s.to_dict() for s in students]


def process_ai_question(question):
    """
    Main entry point for processing AI questions.
    Returns: {"answer": str, "student_ids": list, "students": list, "recommendations": dict}
    """
    try:
        processor = LocalAIProcessor()
        result = processor.process_question(question)
        result["students"] = processor.get_student_dicts(result.get("student_ids", []))
        # Ensure recommendations key exists
        if "recommendations" not in result:
            result["recommendations"] = {}
        return result
    except Exception as e:
        return {
            "answer": f"Error processing question: {str(e)}",
            "student_ids": [],
            "students": [],
            "recommendations": {}
        }
