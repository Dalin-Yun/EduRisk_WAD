## What you will do

Update your backend documentation for Lab 10.

## File

```text
README.md
```

## Add This Section

## Lab 10 Update: Database Integration

In Lab 10, this backend was extended with SQLite database integration using SQLAlchemy.

## Database

```text
SQLite database file:
edurisk.db
```

## New Database Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/db/students` | Read all students from database |
| GET | `/db/students/{student_id}` | Read one student from database |
| POST | `/db/students` | Add a new student to database |

## New Student Request Body

```json
{
  "student_id": "S006",
  "student_name": "Srey Neang",
  "course": "Web App",
  "score": 78,
  "attendance": 82,
  "study_hours": 9,
  "risk_level": "Low Risk"
}
```

## Validation Rules

| Field | Type | Rule |
|---|---|---|
| `student_id` | string | required, unique |
| `student_name` | string | required, not empty |
| `course` | string | required, not empty |
| `score` | integer | 0 to 100 |
| `attendance` | integer | 0 to 100 |
| `study_hours` | integer | 0 or greater |
| `risk_level` | string | required |

## Swagger Documentation

```text
http://127.0.0.1:8000/docs
```

## Expected Result

Your README explains the new database integration.