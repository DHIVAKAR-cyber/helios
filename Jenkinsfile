pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    stages {

        stage('Build Image') {
            steps {
                sh 'docker build -t helios-ci:${BUILD_NUMBER} .'
            }
        }

        stage('Smoke Tests') {
            steps {
                sh '''
                    set -eu

                    CONTAINER="helios-jenkins-ci-${BUILD_NUMBER}"

                    trap 'docker rm -f "$CONTAINER" > /dev/null 2>&1 || true' EXIT

                    docker run --rm -d \
                        --name "$CONTAINER" \
                        -e HELIOS_DB_PATH=/tmp/helios-test.db \
                        helios-ci:${BUILD_NUMBER}

                    READY=0

                    for attempt in $(seq 1 10); do
                        if docker exec "$CONTAINER" python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=2)" 2>/dev/null; then
                            READY=1
                            break
                        fi

                        sleep 1
                    done

                    if [ "$READY" -ne 1 ]; then
                        docker logs "$CONTAINER"
                        exit 1
                    fi

                    docker exec -i "$CONTAINER" \
                        python3 - < tests/smoke_test.py
                '''
            }
        }
    }

    post {
        always {
            sh 'docker image rm helios-ci:${BUILD_NUMBER} || true'
        }

        success {
            echo 'HELIOS CI pipeline succeeded!'
        }

        failure {
            echo 'HELIOS CI pipeline failed!'
        }
    }
}
