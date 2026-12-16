pipeline {
  agent any
  stages {
    stage('Info') {
      steps {
        sh 'ls -la'
        sh 'git log -1 --oneline'
      }
    }
  }
}
