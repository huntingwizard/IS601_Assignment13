# Module 13: JWT Authentication with Front-End and Playwright E2E Tests

A FastAPI application with JWT-based user registration and login, HTML front-end pages with client-side validation, Playwright end-to-end tests, and a GitHub Actions pipeline that tests the app and pushes a Docker image to Docker Hub.

**Docker Hub:** https://hub.docker.com/r/huntingwizard/IS601_Assignment13
**GitHub repository:** https://hub.docker.com/r/huntingwizard/601_module13/tags

## Features

- User registration with duplicate checks, Pydantic validation, and bcrypt password hashing
- User login (username or email) that returns JWT access and refresh tokens, with `401 Unauthorized` for bad credentials
- Front-end pages for registration, login, and a dashboard
- Client-side checks for email format, password strength, and matching confirmation
- JWT stored in `localStorage` and sent in the `Authorization` header
- Unit, integration, and Playwright E2E tests
- CI/CD: Postgres service, tests, Trivy scan, and Docker Hub deployment

## Project Structure

```
app/            FastAPI application (routes, models, schemas, auth)
templates/      Jinja2 pages: layout, index, register, login, dashboard
static/         CSS and JavaScript
tests/unit/         Unit tests
tests/integration/  Integration tests (API and database)
tests/e2e/          Playwright browser tests
.github/workflows/  CI/CD pipeline
```

## Prerequisites

- Python 3.10 or newer
- Docker and Docker Compose
- Git

## Running the Application

### With Docker Compose (recommended)

```bash
git clone https://github.com/<your-github-username>/<your-repo-name>.git
cd <your-repo-name>
docker compose up --build
```

This starts the app, a Postgres database, and pgAdmin.

| Page | URL |
|---|---|
| Home | http://localhost:8000/ |
| Register | http://localhost:8000/register |
| Login | http://localhost:8000/login |
| Dashboard (requires login) | http://localhost:8000/dashboard |
| API docs (Swagger) | http://localhost:8000/docs |
| API docs (ReDoc) | http://localhost:8000/redoc |
| pgAdmin | http://localhost:5050 |

Stop it with `docker compose down`.

### Locally without Docker for the app

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
docker compose up -d db           # start only Postgres
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_db
uvicorn app.main:app --reload
```

## Using the Front End

1. Open `/register` and create an account. All fields are required.
   - Email must be a valid format.
   - Password must be at least 8 characters with an uppercase letter, a lowercase letter, a number, and a special character.
   - Confirm password must match.
2. After a successful registration you are redirected to `/login`.
3. Log in with your username or email. On success the JWT is saved in `localStorage` and you are redirected to `/dashboard`.
4. Invalid credentials show an "Invalid username or password" message and no token is stored.

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user (returns 201) |
| POST | `/auth/login` | Log in with JSON, returns JWT tokens (401 on bad credentials) |
| POST | `/auth/token` | Log in with form data (used by the Swagger "Authorize" button) |
| GET/POST | `/calculations` | List or create calculations (requires token) |
| GET/PUT/DELETE | `/calculations/{id}` | Read, update, or delete a calculation (requires token) |
| GET | `/health` | Health check |

### Manual checks with OpenAPI

1. Open http://localhost:8000/docs.
2. Run `POST /auth/register` with valid data and confirm a `201` response with no password in the body.
3. Run `POST /auth/login` and confirm the response contains `access_token` and `refresh_token`.
4. Click **Authorize**, enter your username and password, then try `POST /calculations`.
5. Try a wrong password at `/auth/login` and confirm a `401` response.

## Running the Tests

The tests use a real Postgres database. The test setup **drops and recreates all tables**, so use a test database and never one with data you need.

```bash
# 1. Start Postgres (this also creates fastapi_test_db)
docker compose up -d db

# 2. Install dependencies and the Playwright browser
pip install -r requirements.txt
playwright install --with-deps chromium

# 3. Point the tests at the test database
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_test_db

# 4. Run each group
pytest tests/unit -v
pytest tests/integration --run-slow -v
pytest tests/e2e -v

# Or run everything
pytest --run-slow -v
```

Useful options:

- `-s` shows server output while the E2E tests run
- `--preserve-db` keeps the test database after the run
- `python -m pytest ...` makes sure the active virtual environment is used

### What the E2E tests cover (`tests/e2e/test_auth_ui.py`)

| Scenario | Expected result |
|---|---|
| Register with valid data | Success message, redirect to login |
| Login with correct credentials | Success message, JWT stored, redirect to dashboard |
| Register with a short password | Client-side error message |
| Register with a password missing a special character | Error message |
| Register with mismatched passwords | Error message |
| Register with a duplicate email | Server error shown in the UI |
| Login with the wrong password | `401`, "Invalid username or password", no token stored |

## CI/CD Pipeline

The workflow in `.github/workflows/test.yml` runs on every push and pull request:

1. **test**: starts a Postgres service, installs dependencies and Chromium, then runs the unit, integration, and Playwright E2E tests.
2. **security**: builds the Docker image and scans it with Trivy for critical and high vulnerabilities.
3. **deploy**: on a push to `main` (after all tests and the scan pass), builds the image and pushes it to Docker Hub.

Required repository secrets: `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`.

## Docker Hub Image

Image: `<your-dockerhub-username>/<your-repo-name>`

The container needs a Postgres database, so run both on the same network:

```bash
docker network create calc-net

docker run -d --name calc-db --network calc-net \
  -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=fastapi_db postgres:17

# wait a few seconds for Postgres to start, then:
docker run --rm -p 8000:8000 --network calc-net \
  -e DATABASE_URL=postgresql://postgres:postgres@calc-db:5432/fastapi_db \
  <your-dockerhub-username>/<your-repo-name>:latest
```

Then open http://localhost:8000/register. Clean up with `docker stop calc-db && docker rm calc-db && docker network rm calc-net`.

## Screenshots

### GitHub Actions workflow (successful run)
![GitHub Actions](screenshots/github-actions.png)

### Playwright E2E tests passing
![Playwright tests](screenshots/playwright-tests.png)

### Registration page
![Register](screenshots/register.png)

### Login page
![Login](screenshots/login.png)

## Reflection

See [REFLECTION.md](REFLECTION.md).

 📦 Project Setup

---

# 🧩 1. Install Homebrew (Mac Only)

> Skip this step if you're on Windows.

Homebrew is a package manager for macOS.  
You’ll use it to easily install Git, Python, Docker, etc.

**Install Homebrew:**

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

**Verify Homebrew:**

```bash
brew --version
```

If you see a version number, you're good to go.

---

# 🧩 2. Install and Configure Git

## Install Git

- **MacOS (using Homebrew)**

```bash
brew install git
```

- **Windows**

Download and install [Git for Windows](https://git-scm.com/download/win).  
Accept the default options during installation.

**Verify Git:**

```bash
git --version
```

---

## Configure Git Globals

Set your name and email so Git tracks your commits properly:

```bash
git config --global user.name "Your Name"
git config --global user.email "your_email@example.com"
```

Confirm the settings:

```bash
git config --list
```

---

## Generate SSH Keys and Connect to GitHub

> Only do this once per machine.

1. Generate a new SSH key:

```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

(Press Enter at all prompts.)

2. Start the SSH agent:

```bash
eval "$(ssh-agent -s)"
```

3. Add the SSH private key to the agent:

```bash
ssh-add ~/.ssh/id_ed25519
```

4. Copy your SSH public key:

- **Mac/Linux:**

```bash
cat ~/.ssh/id_ed25519.pub | pbcopy
```

- **Windows (Git Bash):**

```bash
cat ~/.ssh/id_ed25519.pub | clip
```

5. Add the key to your GitHub account:
   - Go to [GitHub SSH Settings](https://github.com/settings/keys)
   - Click **New SSH Key**, paste the key, save.

6. Test the connection:

```bash
ssh -T git@github.com
```

You should see a success message.

---

# 🧩 3. Clone the Repository

Now you can safely clone the course project:

```bash
git clone <repository-url>
cd <repository-directory>
```

---

# 🛠️ 4. Install Python 3.10+

## Install Python

- **MacOS (Homebrew)**

```bash
brew install python
```

- **Windows**

Download and install [Python for Windows](https://www.python.org/downloads/).  
✅ Make sure you **check the box** `Add Python to PATH` during setup.

**Verify Python:**

```bash
python3 --version
```
or
```bash
python --version
```

---

## Create and Activate a Virtual Environment

(Optional but recommended)

```bash
python3 -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate.bat  # Windows
```

### Install Required Packages

```bash
pip install -r requirements.txt
```

---

# 🐳 5. (Optional) Docker Setup

> Skip if Docker isn't used in this module.

## Install Docker

- [Install Docker Desktop for Mac](https://www.docker.com/products/docker-desktop/)
- [Install Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)

## Build Docker Image

```bash
docker build -t <image-name> .
```

## Run Docker Container

```bash
docker run -it --rm <image-name>
```

---

# 🚀 6. Running the Project

- **Without Docker**:

```bash
python main.py
```

(or update this if the main script is different.)

- **With Docker**:

```bash
docker run -it --rm <image-name>
```

---

# 📝 7. Submission Instructions

After finishing your work:

```bash
git add .
git commit -m "Complete Module X"
git push origin main
```

Then submit the GitHub repository link as instructed.

---

# 🔥 Useful Commands Cheat Sheet

| Action                         | Command                                          |
| ------------------------------- | ------------------------------------------------ |
| Install Homebrew (Mac)          | `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"` |
| Install Git                     | `brew install git` or Git for Windows installer |
| Configure Git Global Username  | `git config --global user.name "Your Name"`      |
| Configure Git Global Email     | `git config --global user.email "you@example.com"` |
| Clone Repository                | `git clone <repo-url>`                          |
| Create Virtual Environment     | `python3 -m venv venv`                           |
| Activate Virtual Environment   | `source venv/bin/activate` / `venv\Scripts\activate.bat` |
| Install Python Packages        | `pip install -r requirements.txt`               |
| Build Docker Image              | `docker build -t <image-name> .`                |
| Run Docker Container            | `docker run -it --rm <image-name>`               |
| Push Code to GitHub             | `git add . && git commit -m "message" && git push` |

---

# 📋 Notes

- Install **Homebrew** first on Mac.
- Install and configure **Git** and **SSH** before cloning.
- Use **Python 3.10+** and **virtual environments** for Python projects.
- **Docker** is optional depending on the project.

---

# 📎 Quick Links

- [Homebrew](https://brew.sh/)
- [Git Downloads](https://git-scm.com/downloads)
- [Python Downloads](https://www.python.org/downloads/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [GitHub SSH Setup Guide](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)
