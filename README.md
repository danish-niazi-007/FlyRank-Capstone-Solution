# University of Mianwali - LMS API

A backend API for a University Learning Management System, built with Django and Django REST Framework. It handles students, teachers, courses, assignments, and submissions, and generates PDF result cards on demand.

This was built as a Capstone project for the BS Computer Science program at the University of Mianwali.

## Concepts Implemented

1. **Database** - SQLite backend storing Students, Teachers, Courses, Enrollments, Assignments, and Submissions, with proper foreign key relationships between them.
2. **API Endpoints** - RESTful endpoints for listing courses, listing assignments, and submitting assignment work, returning correct HTTP status codes (200, 201, 401, 403, 404).
3. **Authentication** - Token-based login for enrolled students. All API routes except login require a valid token, and assignment submission additionally checks that the student is actually enrolled in that course.
4. **Caching Logic** - The "All Available Courses" and "Top Performers" endpoints are cached with Django's cache framework to avoid hitting the database on every request.
5. **PDF Reporting** - A result-card endpoint that generates a student's semester result card as a downloadable PDF on the fly, using ReportLab.

## Tech Stack

- Python 3
- Django 6.1
- Django REST Framework
- SQLite (default, no setup needed)
- ReportLab (PDF generation)

## Project Structure

```
mianwali_lms/          project settings, root urls
lms/                    the app: models, views, serializers, urls
  management/commands/  seed_data.py fills the DB with sample data
requirements.txt
manage.py
```

## Setup & Run

```bash
git clone <repo-url>
cd lms_project

python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows

pip install -r requirements.txt

python manage.py migrate
python manage.py seed_data      # loads sample students, teachers, courses

python manage.py runserver
```

The API will be live at `http://127.0.0.1:8000/api/`.

Sample login (created by `seed_data`):

```
username: danish.khan
password: student123
```

An admin user is also created: `admin` / `admin123` (use it to browse `/admin/`).

## API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/login/` | No | Returns an auth token for a username/password |
| GET | `/api/courses/` | Token | List all courses (cached) |
| GET | `/api/courses/<id>/` | Token | Get a single course |
| GET | `/api/courses/top-performers/` | Token | Top 5 students by average marks (cached) |
| GET | `/api/assignments/?course=<id>` | Token | List assignments, optionally filtered by course |
| POST | `/api/submissions/` | Token | Submit an assignment (must be enrolled in the course) |
| GET | `/api/students/<id>/result-card/` | Token | Download the student's result card as a PDF |

### Example: Login

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -d "username=danish.khan&password=student123"
```

Response:

```json
{"token": "26e27d49d1fd1cbfcd091f35d5cac0a9e2477501"}
```

### Example: Authenticated request

```bash
curl -H "Authorization: Token <your-token>" http://127.0.0.1:8000/api/courses/
```

### Example: Submit an assignment

```bash
curl -X POST -H "Authorization: Token <your-token>" \
  http://127.0.0.1:8000/api/submissions/ \
  -d "assignment=1&content=My submitted solution"
```

### Example: Download result card

```bash
curl -H "Authorization: Token <your-token>" \
  http://127.0.0.1:8000/api/students/1/result-card/ \
  -o result_card.pdf
```

## Notes on Design Choices

- **Token auth over JWT**: for a capstone-scope project, DRF's built-in `TokenAuthentication` is simpler to set up and demo, and still meets the "secure protected routes" requirement without adding an extra dependency.
- **Manual caching over `cache_page`**: caching is done explicitly inside the view (`cache.get` / `cache.set`) rather than with the `@cache_page` decorator, so it's obvious in the code exactly what's cached and for how long, and so authenticated requests still work correctly (the decorator caches per-URL regardless of user, which isn't what we want here).
- **LocMemCache**: used instead of Redis/Memcached so the project runs on a clean machine with zero extra setup. Swapping `CACHES` in `settings.py` for a Redis backend in production is a one-line change.
- **A student can only access their own result card** (unless the requester is staff), enforced in the view itself.

## Admin Panel

All models are registered in Django admin. After creating a superuser (or using the seeded `admin` account), visit `/admin/` to inspect and edit data directly.
