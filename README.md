# School Management System API (DRF)

A production-ready REST API built with Django and Django REST Framework for managing school operations including user roles, students, tasks, automated rank sheets, and library book tracking.

## Features
- **JWT Authentication & Roles:** Register, Login, Token Refresh, and User Profile management with `Admin`, `Teacher`, and `Student` roles.
- **Student Management:** Full CRUD with search, filtering, and ordering.
- **Task Tracking:** Assign tasks to students with completion status.
- **Automated Rank Sheets:** Automatic calculation of total marks, average, and pass/fail results.
- **Library Management:** Manage books and track book issues/returns.
- **Interactive API Docs:** Built-in Swagger UI powered by `drf-spectacular`.

## Tech Stack
- Python, Django, Django REST Framework
- SimpleJWT, django-filter, drf-spectacular
- MySQL, WhiteNoise, Gunicorn

## Setup Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/Thiyagu2006/School-Management-System-DRF.git](https://github.com/Thiyagu2006/School-Management-System-DRF.git)
   cd School-Management-System-DRF