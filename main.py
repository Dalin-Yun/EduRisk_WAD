from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field
from sqlalchemy import create_engine
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import Session

# Fast API Import
app = FastAPI(
    title="EduRisk Analytics API",
    description="A beginner FastAPI backend for EduRisk Analytics.",
    version="1.0.0"
)

# Create SQLite
DATABASE_URL = "sqlite:///./edurisk.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# Create a Pydantic Response Schema
class StudentResponse(BaseModel):
    id: int
    student_id: str
    student_name: str
    course: str
    score: int
    attendance: int
    study_hours: int
    risk_level: str

    class Config:
        from_attributes = True

# Create a Pydantic Request Schema
# Create the base model
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, unique=True, index=True)
    student_name = Column(String)
    course = Column(String)
    score = Column(Integer)
    attendance = Column(Integer)
    study_hours = Column(Integer)
    risk_level = Column(String)

# Create Database tables
Base.metadata.create_all(bind=engine)

# Create Database Session Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Add Student Data
students = [
    {
        "student_id": "S001",
        "student_name": "Sok Dara",
        "course": "Web App",
        "score": 85,
        "attendance": 90,
        "study_hours": 12,
        "risk_level": "Low Risk"
    },
    {
        "student_id": "S002",
        "student_name": "Chan Sophea",
        "course": "Python",
        "score": 68,
        "attendance": 75,
        "study_hours": 8,
        "risk_level": "Medium Risk"
    },
    {
        "student_id": "S003",
        "student_name": "Vuthy",
        "course": "Statistics",
        "score": 45,
        "attendance": 55,
        "study_hours": 4,
        "risk_level": "High Risk"
    },
    {
        "student_id": "S004",
        "student_name": "Malis",
        "course": "Python",
        "score": 92,
        "attendance": 95,
        "study_hours": 15,
        "risk_level": "Low Risk"
    },
    {
        "student_id": "S005",
        "student_name": "Rithy",
        "course": "Web App",
        "score": 52,
        "attendance": 58,
        "study_hours": 5,
        "risk_level": "High Risk"
    }
]

# Create a Seed Function
def seed_students():
    db = SessionLocal()

    if db.query(StudentDB).count() == 0:
        sample_students_db = [
            StudentDB(**student) for student in students
        ]

        db.add_all(sample_students_db)
        db.commit()

    db.close()

# Call the seed function
seed_students()

# Create a request schema for adding a new students to the database
class StudentCreate(BaseModel):
    student_id: str = Field(min_length=1)
    student_name: str = Field(min_length=1)
    course: str = Field(min_length=1)
    score: int = Field(ge=0, le=100)
    attendance: int = Field(ge=0, le=100)
    study_hours: int = Field(ge=0)
    risk_level: str = Field(min_length=1)
class RiskCheckRequest(BaseModel):
    student_name: str = Field(
        min_length=1,
        description="Student full name"
    )
    course: str = Field(
        min_length=1,
        description="Course name"
    )
    score: int = Field(
        ge=0,
        le=100,
        description="Student score from 0 to 100"
    )
    attendance: int = Field(
        ge=0,
        le=100,
        description="Attendance percentage from 0 to 100"
    )
    study_hours: int = Field(
        ge=0,
        description="Weekly study hours"
    )
    notes: str | None = Field(
        default=None,
        description="Optional note about the student"
    )

# Fast API App Object
@app.get("/")
def home():
    return {
        "message": "EduRisk Analytics API is running",
        "version": "Lab 10",
        "status": "success",
        "available_endpoints": [
            "/students",
            "/summary",
            "/students/{student_id}",
            "/courses/{course_name}",
            "/filter-students",
            "/risk-check",
            "/db/students",
            "/db/students/{student_id}",
            "/docs"
        ]
    }

# Add Student Endpoint
@app.get("/students")
def get_students():
    return {
        "status": "success",
        "count": len(students),
        "students": students
    }

# Add Summary Endpoint
@app.get("/summary")
def get_summary():
    total_students = len(students)
    average_score = sum(s["score"] for s in students) / total_students
    average_attendance = sum(s["attendance"] for s in students) / total_students

    high_risk_count = sum(
        1 for s in students if s["risk_level"] == "High Risk"
    )

    return {
        "status": "success",
        "total_students": total_students,
        "average_score": round(average_score, 2),
        "average_attendance": round(average_attendance, 2),
        "high_risk_students": high_risk_count
    }

# Add A Path Parameter Endpoint (Get_student ID)
@app.get("/students/{student_id}")
def get_student_by_id(student_id: str):
    for student in students:
        if student["student_id"] == student_id:
            return {
                "status": "success",
                "student": student
            }

    return {
        "status": "error",
        "message": "Student not found"
    }

# Add Course Path Parameter Endpoint (Get_course name)
@app.get("/courses/{course_name}")
def get_students_by_course(course_name: str):
    results = [
        student for student in students
        if student["course"].lower() == course_name.lower()
    ]

    return {
        "status": "success",
        "course": course_name,
        "count": len(results),
        "students": results
    }

# Add Query Parameter Endpoint (Get_filter students)
@app.get("/filter-students")
def filter_students(
    course: str | None = None,
    risk_level: str | None = None
):
    results = students

    if course:
        results = [
            student for student in results
            if student["course"].lower() == course.lower()
        ]

    if risk_level:
        results = [
            student for student in results
            if student["risk_level"].lower() == risk_level.lower()
        ]

    return {
        "status": "success",
        "filters": {
            "course": course,
            "risk_level": risk_level
        },
        "count": len(results),
        "students": results
    }

# Create a Simple POST /risk-check Endpoint
@app.post("/risk-check")
def risk_check(data: RiskCheckRequest):
    if data.score < 60 or data.attendance < 70:
        risk_level = "High Risk"
        message = "Student needs urgent academic support."
        recommendation = "Schedule advising and review attendance."

    elif data.score < 75 or data.attendance < 80:
        risk_level = "Medium Risk"
        message = "Student may need additional monitoring."
        recommendation = "Encourage study planning and follow-up."

    else:
        risk_level = "Low Risk"
        message = "Student appears on track."
        recommendation = "Continue regular monitoring."

    return {
        "status": "success",
        "student_name": data.student_name,
        "course": data.course,
        "score": data.score,
        "attendance": data.attendance,
        "study_hours": data.study_hours,
        "risk_level": risk_level,
        "message": message,
        "recommendation": recommendation,
        "notes": data.notes
    }

# Create an endpoint that reads all students from the database
@app.get("/db/students", response_model=list[StudentResponse])
def get_db_students(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()

    return {
        "status": "success",
        "count": len(students),
        "students": students
    }

# Create an endpoint that reads one student by student ID
@app.get("/db/students/{student_id}", response_model=StudentResponse)
def get_db_student(student_id: str, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(
        StudentDB.student_id == student_id
    ).first()

    if student is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Student not found")

    return student

# Create an endpoint that adds a new student to the database
@app.post("/db/students", response_model=StudentResponse)
def create_db_student(
    data: StudentCreate,
    db: Session = Depends(get_db)
):
    existing_student = db.query(StudentDB).filter(
        StudentDB.student_id == data.student_id
    ).first()

    if existing_student:
        from fastapi import HTTPException
        raise HTTPException(status_code=409, detail="Student ID already exists")

    new_student = StudentDB(**data.model_dump())

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student
