# Education Management System - Backend (Phase 1)

## Features
- User registration and authentication (Student/Teacher) with JWT
- Course management (CRUD by Teacher)
- Lesson and content management (video, audio, text, PDF)
- Student enrollment in courses (paid/free courses – payment integration will be added in the next phase)
- Student progress tracking per lesson (progress percentage and completion)

## Installation & Setup
1. Clone the repository: `git clone ...`
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`
6. Create a superuser: `python manage.py createsuperuser`
7. Run the server: `python manage.py runserver`

## Main API Endpoints
- `POST /api/users/register/` – User registration
- `POST /api/token/` – Obtain JWT token
- `GET /api/courses/` – List all courses
- `POST /api/courses/{id}/enroll/` – Enroll in a course
- `POST /api/progress/mark_complete/` – Mark a lesson as completed
- Interactive documentation: `/api/docs/`

## Project Status
Phase 1 (complete backend) is finished. Next phases will include payment gateway integration, frontend development, and additional features.
