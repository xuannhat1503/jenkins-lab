pipeline {
  agent any

  options {
    timestamps()
    timeout(time: 30, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '10'))
    disableConcurrentBuilds()
  }

  environment {
    AWS_REGION = 'us-east-1'
    CLUSTER    = 'jenkins-lab'
    ACCOUNT_ID = sh(script: 'aws sts get-caller-identity --query Account --output text', returnStdout: true).trim()
    ECR        = "${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
    IMAGE      = "${ECR}/flask-jenkins-lab"
    TAG        = "${env.BUILD_NUMBER}"
    KUBECONFIG = "${WORKSPACE}/.kubeconfig"
  }

  stages {
    stage('Lint & Test') {
      agent { docker { image 'python:3.12-slim'; reuseNode true } }
      steps {
        sh '''
          export HOME=$WORKSPACE
          python -m venv .venv && . .venv/bin/activate
          pip install -q -r requirements.txt
          flake8 app tests
          mkdir -p reports && pytest --junitxml=reports/junit.xml
        '''
      }
      post { always { junit 'reports/junit.xml' } }
    }

    stage('Build Image') {
      steps { sh 'docker build -t $IMAGE:$TAG .' }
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

    stage('Deploy Staging') {
      when { branch 'main' }
      steps { script { deployTo('staging') } }
    }

    stage('Smoke Test') {
      when { branch 'main' }
      steps {
        sh '''
          kubectl run smoke-$BUILD_NUMBER -n staging --rm -i --restart=Never \
            --image=curlimages/curl -- \
            curl -fsS --retry 5 --retry-connrefused http://flask-app/health
        '''
      }
    }

    stage('Approve Production') {
      when { branch 'main' }
      steps {
        timeout(time: 15, unit: 'MINUTES') {
          input message: "Deploy ${env.TAG} lên PRODUCTION?", ok: 'Deploy'
        }
      }
    }

    stage('Deploy Production') {
      when { branch 'main' }
      steps { script { deployTo('prod') } }
      post {
        failure {
          echo 'Deploy prod lỗi, đang rollback...'
          sh 'kubectl rollout undo deployment/flask-app -n prod || true'
        }
      }
    }
  }

  post {
    success {
      script {
        if (env.BRANCH_NAME == 'main') {
          sh '''
            echo "Staging: http://$(kubectl get svc flask-app -n staging -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')"
            echo "Prod:    http://$(kubectl get svc flask-app -n prod -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')"
          '''
        }
      }
    }
    // cleanup chạy SAU success/failure; dùng always thì cleanWs() xóa .kubeconfig trước khi success gọi kubectl
    cleanup {
      sh 'docker image prune -f || true'
      cleanWs()
    }
  }
}

def deployTo(String ns) {
  sh """
    aws eks update-kubeconfig --name \$CLUSTER --region \$AWS_REGION
    sed "s|IMAGE_PLACEHOLDER|\$IMAGE:\$TAG|" k8s/app.yaml | kubectl apply -n ${ns} -f -
    kubectl rollout status deployment/flask-app -n ${ns} --timeout=180s
  """
}
