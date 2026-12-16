pipeline {
  agent any

  options {
    timestamps()
    buildDiscarder(logRotator(numToKeepStr: '10'))
  }

  environment {
    AWS_REGION = 'us-east-1'
    ACCOUNT_ID = sh(script: 'aws sts get-caller-identity --query Account --output text', returnStdout: true).trim()
    ECR        = "${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
    IMAGE      = "${ECR}/flask-jenkins-lab"
    TAG        = "${env.BUILD_NUMBER}"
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

    stage('Build Image') {
      steps {
        sh 'docker build -t $IMAGE:$TAG .'
      }
    }

    stage('Push ECR') {
      when { branch 'main' }
      steps {
        sh '''
          aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR
          docker push $IMAGE:$TAG
        '''
      }
    }
  }
}
