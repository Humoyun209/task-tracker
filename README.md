---

Task Management System (Django REST Framework)

A simple Task Management System built with Django REST Framework, featuring JWT authentication, project and task management APIs, and Swagger documentation.

---

## 📦 Tech Stack

* Python 3.12
* Django REST Framework
* SQLite (default)
* Docker & Docker Compose
* JWT authentication (`djangorestframework-simplejwt`)
* Swagger/OpenAPI documentation (`drf-spectacular`)

---

## 🚀 Local Setup with Docker

### 1. Build and run the Docker container

```bash
docker-compose up --build
```

This will:

* Install dependencies
* Apply database migrations
* Start the Django server at `http://127.0.0.1:3030`

---

### 2. Access the API

* **Swagger UI**: [http://localhost:8000/api/docs/](http://127.0.0.1:3030/api/docs/)
* **Redoc**: [http://localhost:8000/api/redoc/](http://127.0.0.1:3030/api/redoc/)

---

### 3. API Endpoints

#### Authentication

* `POST /api/auth/register/` – register a new user
* `POST /api/auth/login/` – obtain JWT token
* `POST /api/auth/refresh/` – refresh JWT token

#### Projects

* `GET /api/projects/` – list user projects
* `POST /api/projects/` – create a new project
* `GET /api/projects/{id}/` – project details

#### Tasks

* `GET /api/tasks/` – list tasks (filter by status, priority, project)
* `POST /api/tasks/` – create a new task
* `PATCH /api/tasks/{id}/` – update task
* `PATCH /api/tasks/{id}/status/` – update task status
* `DELETE /api/tasks/{id}/` – delete a task

---

### 4. Run Tests

Inside the container, run:

```bash
docker compose exec web python manage.py test
```

This will run all unit tests for authentication, projects, and tasks.

---

### 5. Notes

* The project uses **SQLite**, so no separate database setup is required.
* Default server URL: `http://localhost:3030`
* API documentation is available via Swagger and Redoc.

---