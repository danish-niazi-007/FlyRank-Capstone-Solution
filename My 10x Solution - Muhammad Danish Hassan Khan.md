# My 10x Solution
**University Learning Management System (LMS) API**

**Submitted by:** Muhammad Danish Hassan Khan
**Program:** BS Computer Science, University of Mianwali
**Project Type:** Capstone Project - Backend API

---

## 1. Project Overview

This project is a backend API for a University Learning Management System, built using Python, Django, and Django REST Framework. It models the core academic workflow of a university department: teachers are assigned to courses, students enroll in those courses, assignments are posted per course, students submit their work, and a final semester result card can be generated as a PDF at any time.

The goal was to build something that mirrors a real university backend, not a toy CRUD app, while keeping the codebase small enough that every design decision can be explained and defended in a viva.

## 2. The 5 Core Concepts

### 2.1 Database (SQLite)

Six related models back the system: `Teacher`, `Course`, `Student`, `Enrollment`, `Assignment`, and `Submission`. `Enrollment` is a through-table connecting `Student` and `Course`, storing per-course marks and grade, which is what makes the "Top Performers" and "Result Card" features possible without duplicating data. SQLite was used because it ships with Python, needs no server, and is more than sufficient for a project of this scope - the `DATABASES` setting is the only thing that would need to change to move to PostgreSQL later.

The database is seeded with realistic dummy data for the University of Mianwali: two teachers in the Computer Science department, three courses (Web Application Development, Database Systems, Software Engineering), and four students with varying marks, via a custom `seed_data` management command.

### 2.2 API Endpoints

The API exposes REST endpoints for listing courses, listing assignments (optionally filtered by course), submitting assignment work, viewing top performers, and downloading a result card. Each endpoint returns the correct status code for what actually happened - `200` for successful reads, `201` when a submission is created, `401` when no token is provided, `403` when a student tries to access something that isn't theirs, and `404` when a student ID doesn't exist. This was intentional: a lot of student projects return `200` for everything, which doesn't reflect how a real API behaves.

### 2.3 Authentication

Login is handled through DRF's token authentication (`/api/auth/login/`), which exchanges a username and password for a token. Every other endpoint requires that token in the `Authorization` header. This was chosen over building a custom JWT flow because it meets the actual requirement - "protected routes are actually protected" - without adding complexity that doesn't add value at this scope.

Protection is enforced at two levels:
- **Route level** - `IsAuthenticated` is the default permission class project-wide, so a missing or invalid token is rejected before a view even runs.
- **Business logic level** - a student can only submit work for a course they are actually enrolled in (checked against the `Enrollment` table), and can only download their own result card unless they're staff. This second layer is what separates "the endpoint has a login screen" from "the endpoint is actually secure."

### 2.4 Caching Logic

The "All Available Courses" and "Top Performers" endpoints are cached using Django's cache framework (`LocMemCache`), since these are read frequently by every logged-in student but change rarely. The first request computes the data and stores it in the cache for 15 minutes; every request after that is served straight from memory without touching the database at all.

This was done with explicit `cache.get()` / `cache.set()` calls inside the view rather than the `@cache_page` decorator, on purpose. `cache_page` caches the raw response per-URL and doesn't play well with authenticated, per-user APIs - it's built for public pages. Doing it manually keeps full control over what's cached, for how long, and makes the caching logic visible in the code instead of hidden behind a decorator, which matters both for correctness and for being able to explain it clearly.

### 2.5 PDF Reporting

The result card endpoint (`/api/students/<id>/result-card/`) builds a PDF on the fly using ReportLab - no template files, no external service. It pulls the student's enrollments, lists each course with its credit hours, marks, and grade, computes the average, and streams the finished PDF back as a file download with the correct `Content-Disposition` header. This was tested by actually generating and opening a result card during development, not just assumed to work.

## 3. Why This Isn't Over-Engineered

Every piece in this project earns its place:
- No custom user model - Django's built-in `User` is extended via one-to-one `Student` / `Teacher` profiles, which is the standard, well-documented pattern.
- No JWT, no Celery, no Redis, no Docker - none of these were needed to satisfy the five required concepts, and adding them would only make the project harder to run and harder to explain.
- No serializer or view does more than one job. `SubmissionCreateSerializer` only handles the write path; `SubmissionSerializer` (read) is kept separate rather than overloading one serializer with conditional logic.

The project runs on a completely clean machine with three `pip install` packages and two `manage.py` commands - that was a deliberate constraint throughout.

## 4. How to Run It

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Then log in with `danish.khan` / `student123` against `/api/auth/login/` to get a token, and use that token against any other endpoint. Full endpoint documentation and example `curl` commands are in `README.md`.

## 5. What I'd Add With More Time

- Pagination on the courses/assignments list endpoints for larger datasets.
- Automatic cache invalidation on `Enrollment` save (currently it's time-based, which is simpler but means marks updates take up to 15 minutes to reflect in "Top Performers").
- A refresh-token flow if this were ever exposed outside a university network.

These were left out deliberately rather than by oversight - they weren't required by the five concepts and would have added surface area without adding evaluatable value.
