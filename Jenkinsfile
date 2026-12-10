pipeline {
    agent {
        label 'docker'
}
    options {
        disableConcurrentBuilds()
        timeout(time: 10, unit: 'MINUTES')
        timestamps()
    }

    stages {

        stage('Initialize') {
            steps {
                script {
                    env.CI_ID = sh(
                        script: '''
                            printf '%s\\n' "$JOB_NAME:$BUILD_NUMBER" |
                            sha256sum | cut -c 1-24
                        ''',
                        returnStdout: true
                    ).trim()

                    env.CI_IMAGE = "helios-ci:${env.CI_ID}"
                    env.CI_CONTAINER = "helios-test-${env.CI_ID}"
                }

                echo "Branch: ${env.BRANCH_NAME}"
                echo "Build: ${env.BUILD_NUMBER}"
                echo "Image: ${env.CI_IMAGE}"
            }
        }

        stage('Build Image') {
            steps {
                sh 'docker build -t "$CI_IMAGE" .'
            }
        }

        stage('Smoke Tests') {
            steps {
                sh '''
                    set -eu

                    docker run --rm -d \
                        --name "$CI_CONTAINER" \
                        -e HELIOS_DB_PATH=/tmp/helios-test.db \
                        "$CI_IMAGE"

                    READY=0

                    for attempt in $(seq 1 10); do
                        if docker exec "$CI_CONTAINER" python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=2)" 2>/dev/null; then
                            READY=1
                            break
                        fi

                        sleep 1
                    done

                    if [ "$READY" -ne 1 ]; then
                        echo "Server failed readiness check"
                        exit 1
                    fi

                    docker exec -i "$CI_CONTAINER" \
                        python3 - < tests/smoke_test.py
                '''
            }
        }
    }

    post {
        failure {
            sh '''
                if [ -n "${CI_CONTAINER:-}" ]; then
                    docker logs "$CI_CONTAINER" || true
                fi
            '''
        }

        cleanup {
            sh '''
                if [ -n "${CI_CONTAINER:-}" ]; then
                    docker rm -f "$CI_CONTAINER" || true
                fi

                if [ -n "${CI_IMAGE:-}" ]; then
                    docker image rm "$CI_IMAGE" || true
                fi
            '''
        }
    }
}
