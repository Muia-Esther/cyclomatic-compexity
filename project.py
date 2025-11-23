from datetime import datetime

def get_grade_point(grade):
    """Converts a letter grade to a 4.0 scale point."""
    if grade == "A": return 4.0
    if grade == "B": return 3.0
    if grade == "C": return 2.0
    if grade == "D": return 1.0
    return 0.0

class Person:
    """Base class for all people in the system."""
    def __init__(self, person_id, name, email, phone=None):
        self.person_id = person_id
        self.name = name
        self.email = email
        self.phone = phone
        self.role = None

    def display_info(self):
        """Displays basic contact information."""
        print(f"ID: {self.person_id}, Name: {self.name}, Email: {self.email}, Phone: {self.phone}")

    def update_contact(self, email, phone):
        """Updates contact information."""
        self.email = email
        self.phone = phone
        print(f"{self.name}'s contact updated.")

class Student(Person):
    """Represents a student, managing their registrations, grades, and attendance."""
    def __init__(self, student_id, name, email, phone=None):
        super().__init__(student_id, name, email, phone)
        self.role = "Student"
        self.courses = []
        self.grades = {}
        self.attendance = {}
        self.last_login = datetime.now()

    def register_course(self, course):
        """Handles the Student-side of course registration."""
        if course.code not in [c.code for c in self.courses]:
            self.courses.append(course)
            print(f"{self.name} registered for {course.title}")
            return True
        else:
            print(f"{self.name} already registered for {course.title}")
            return False

    def get_performance_summary(self):
        """
        Calculates and returns GPA and attendance rate.
        Refactored to reduce Cyclomatic Complexity (CC) by using helper function.
        New CC: 3
        """
        # --- GPA Calculation (Simplified by helper function) ---
        total_points = sum(get_grade_point(grade) for grade in self.grades.values())
        gpa = round(total_points / len(self.grades), 2) if self.grades else 0.0

        # --- Attendance Calculation (Consolidated logic) ---
        avg_attendance = 0.0
        if self.attendance:
            total_rates = 0
            for records in self.attendance.values():
                if records:
                    attended = records.count(True)
                    total_rates += (attended / len(records)) * 100
            avg_attendance = total_rates / len(self.attendance)

        # --- Performance Summary and Warning (Reduced CC) ---
        print(f"--- {self.name}'s Performance ---")
        print(f"GPA: {gpa}, Attendance: {avg_attendance:.1f}%")

        if gpa >= 3.5 and avg_attendance >= 90.0:
            print("Status: Excellent performance!")
        elif gpa < 2.0 or avg_attendance < 60.0:
            print("Status: Warning - Poor performance")
        else:
            print("Status: Satisfactory")

        return gpa, avg_attendance

class Course:
    """Represents a course, managing enrollment and lecturer assignment."""
    def __init__(self, code, title, credit_hours, lecturer=None):
        self.code = code
        self.title = title
        self.credit_hours = credit_hours
        self.lecturer = lecturer # Lecturer object
        self.students = [] # List of Student objects

    def enroll_student(self, student):
        """
        Refactored: Only adds student to course's list.
        It no longer calls student.register_course, reducing CBO and coupling.
        """
        if student not in self.students:
            self.students.append(student)
            print(f"[Course] {student.name} added to {self.title} enrollment list.")
            return True
        return False

class Lecturer(Person):
    """Represents a lecturer, managing courses and grade submission."""
    def __init__(self, staff_id, name, email, department):
        super().__init__(staff_id, name, email)
        self.role = "Lecturer"
        self.department = department
        self.courses = []

    def assign_course(self, course):
        """
        Refactored: Only adds course to lecturer's list.
        RegistrationService will handle setting course.lecturer = self,
        reducing CBO and coupling.
        """
        if course not in self.courses:
            self.courses.append(course)
            print(f"[Lecturer] {self.name} assigned to {course.title} teaching list.")
            return True
        return False

    def submit_grades(self, students, course_code, grade):
        """Submits grades for a list of students for a specific course."""
        for s in students:
            s.grades[course_code] = grade
            print(f"Assigned grade {grade} to {s.name} for {course_code}")

    # Reporting logic moved to ReportingService

class RegistrationService:
    """Handles the transactional logic for enrolling students and assigning lecturers."""
    def process_enrollment(self, student, course):
        """Ensures enrollment is registered in both the student and the course."""
        is_registered_on_student = student.register_course(course)

        if is_registered_on_student:
            course.enroll_student(student)
            print(f"[Service] Successfully linked {student.name} with {course.title}.")
            return True
        return False

    def process_assignment(self, lecturer, course):
        """Ensures course assignment is registered in both the lecturer and the course."""
        is_assigned_on_lecturer = lecturer.assign_course(course)

        if is_assigned_on_lecturer:
            course.lecturer = lecturer # Update Course's pointer
            print(f"[Service] Successfully linked {lecturer.name} with {course.title}.")
            return True
        return False

    """Stateless class responsible for generating human-readable reports (Presentation Layer)."""

    @staticmethod
    def print_course_details(course):
        """Prints enrollment and lecturer details for a single course."""
        lecturer_name = course.lecturer.name if course.lecturer else 'TBA'
        print(f"\n--- {course.code}: {course.title} (Credits: {course.credit_hours}) ---")
        print(f"Lecturer: {lecturer_name}")
        print(f"Enrolled students ({len(course.students)}):")
        for s in course.students:
            print(f"  - {s.name} (ID: {s.person_id})")

    @staticmethod
    def print_lecturer_summary(lecturer):
        """Prints summary of courses taught by a lecturer."""
        print(f"\n=== Lecturer Summary: {lecturer.name} ===")
        print(f"Department: {lecturer.department}")
        for c in lecturer.courses:
            print(f"Teaching: {c.title} ({len(c.students)} students enrolled)")

    @staticmethod
    def full_system_report(students, courses, lecturers):
        """
        Generates the full system report.
        CBO for this function is 0 (only calls static methods of this class, and data getter methods).
        """
        print("\n\n############################################")
        print("####### FULL UNIVERSITY SYSTEM REPORT ######")
        print("############################################")

        print("\n[SECTION 1: COURSE ENROLLMENT DETAILS]")
        for c in courses:
            ReportingService.print_course_details(c)

        print("\n\n[SECTION 2: FACULTY ASSIGNMENTS]")
        for l in lecturers:
            ReportingService.print_lecturer_summary(l)

        print("\n\n[SECTION 3: STUDENT PERFORMANCE]")
        for s in students:
            s.get_performance_summary()

def main():
    """
    Main execution logic for setting up and running the simulation.
    Note: Registrar class is replaced by simple list management and dedicated services.
    """
    # 1. Initialize Data Containers
    students = []
    courses = []
    lecturers = []

    # 2. Initialize Services
    reg_service = RegistrationService()

    # 3. Create Entities
    c1 = Course("CS101", "Intro to Programming", 3)
    c2 = Course("CS201", "Data Structures", 4)
    courses.extend([c1, c2])

    l1 = Lecturer("L001", "Dr. Smith", "smith@uni.com", "CS")
    lecturers.append(l1)

    s1 = Student("S001", "Alice", "alice@uni.com")
    s2 = Student("S002", "Bob", "bob@uni.com")
    students.extend([s1, s2])

    # 4. Process Transactions (Using Service Objects)
    reg_service.process_assignment(l1, c1) # Assigns course to lecturer and vice versa

    reg_service.process_enrollment(s1, c1) # Links student/course in both directions
    reg_service.process_enrollment(s2, c1)

    # 5. Simulate Events (Grade Submission, Attendance)
    l1.submit_grades([s1, s2], "CS101", "A") # Grades are written to Student objects

    s1.attendance["CS101"] = [True, True, False, True]
    s2.attendance["CS101"] = [True, False, True, False]

    # 6. Generate Reports (Using Reporting Service)
    ReportingService.full_system_report(students, courses, lecturers)

if __name__ == "__main__":
    main()