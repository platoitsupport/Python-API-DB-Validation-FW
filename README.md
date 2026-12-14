# Python API + Database Integrity Suite

Python integration-test framework combining Requests, strict Pydantic contracts, SQLAlchemy 2, and PostgreSQL via Psycopg 3. Docker Compose starts the reference API and the PostgreSQL database it actually uses, so API responses and direct database assertions cover the same persisted state.

## What is covered

- Two successful booking cases validate the strict response model and matching PostgreSQL row.
- Invalid input returns HTTP 422 and does not create a database row.
- Overlapping stays for the same room return HTTP 409, with the original row preserved.
- An invalid ISO calendar date is rejected by the Pydantic request model.
- API-created rows are cleaned up through SQLAlchemy fixture teardown.

The included FastAPI service is a local reference target. PostgreSQL enforces date integrity and prevents overlapping room reservations with an exclusion constraint.

## Requirements

- Python 3.11 or newer
- Docker Desktop or Docker Engine with Docker Compose v2
- Ports 8000 and 5432 available

## Install and run on Windows

From the project directory in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
docker compose up -d --build --wait
python -m ruff check .
python -m pytest
docker compose down
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe -m ...` instead. For local overrides, copy `.env.example` to `.env`; keep `DATABASE_URL` consistent with the PostgreSQL settings.

## Reports

- Self-contained pytest HTML report: `pytest-report.html`
- Allure results: `allure-results/`
- Generate and open the interactive Allure report with Allure Commandline:

```powershell
allure generate allure-results --clean -o allure-report
allure open allure-report
```

## Jenkins

The root `Jenkinsfile` targets a Windows agent with Python 3.11+, the `py` launcher, Docker Compose v2, and the Allure Jenkins plugin/Commandline configured. Configure a Jenkins JDK installation named `JDK21` for the Allure publisher. Create a Pipeline job using **Pipeline script from SCM**. It creates a virtual environment, installs the project and test dependencies, starts the Compose services, runs Ruff and pytest, publishes Allure, archives the HTML report, and shuts down the services.

The default PostgreSQL credentials are only for local testing. Use Jenkins Credentials or another secret manager for non-demo environments; never commit production credentials.
