pipeline {
  agent any
  options {
    timestamps()
    buildDiscarder(logRotator(numToKeepStr: '10'))
  }
  stages {
    stage('Lint & Test') {
      agent {
        docker { image 'python:3.12-slim'; reuseNode true }
      }
      steps {
        sh '''
          export HOME=$WORKSPACE
          python -m venv .venv
          . .venv/bin/activate
          pip install -q -r requirements.txt
          flake8 app tests
          mkdir -p reports
          pytest --junitxml=reports/junit.xml
        '''
      }
      post {
        always { junit 'reports/junit.xml' }
      }
    }
  }
}
