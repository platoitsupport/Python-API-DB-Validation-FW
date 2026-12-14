pipeline {
    agent any

    environment {
        PYTHONUTF8 = '1'
        PYTHONUNBUFFERED = '1'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 45, unit: 'MINUTES')
    }

    stages {
        stage('Create virtual environment') {
            steps {
                bat 'py -3 -m venv .venv'
            }
        }

        stage('Install dependencies') {
            steps {
                bat '.venv\\Scripts\\python.exe -m pip install --upgrade pip'
                bat '.venv\\Scripts\\python.exe -m pip install -e ".[dev]"'
            }
        }

        stage('Start PostgreSQL and API') {
            steps {
                bat 'docker compose up -d --build --wait'
            }
        }

        stage('Lint and test') {
            steps {
                bat '.venv\\Scripts\\python.exe -m ruff check .'
                bat '.venv\\Scripts\\python.exe -m pytest'
            }
        }
    }

    post {
        always {
            bat 'docker compose down --remove-orphans'

            script {
                if (fileExists('allure-results')) {
                    allure includeProperties: false,
                           jdk: 'JDK21',
                           results: [[path: 'allure-results']]
                } else {
                    echo 'No Allure results were generated.'
                }
            }

            archiveArtifacts artifacts: 'pytest-report.html,allure-results/**',
                             allowEmptyArchive: true
        }
    }
}
