
pipeline {
    agent {
        label 'docker'
    }

    options {
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
        timestamps()
        buildDiscarder(logRotator(
            numToKeepStr: '20',
            artifactNumToKeepStr: '10'
        ))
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
                    env.REPORT_DIR = "reports-${env.CI_ID}"
                }

                sh 'mkdir -p "$REPORT_DIR"'

                echo "Branch: ${env.BRANCH_NAME}"
                echo "Build: ${env.BUILD_NUMBER}"
                echo "Image: ${env.CI_IMAGE}"
            }
        }

        stage('Security Preflight') {
            steps {
                sh '''
                    set -eu

                    id
                    command -v docker
                    docker info >/dev/null

                    command -v trivy
                    trivy --version

                    test -r trivy.yaml
                    test -r .trivyignore.yaml

                    echo "Security preflight passed"
                '''
            }
        }

        stage('Source Security Scan') {
            steps {
                sh '''
                    set -eu

                    trivy fs \
                        --scanners secret \
                        --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL \
                        --ignorefile "" \
                        --exit-code 1 \
                        --skip-dirs "$REPORT_DIR" \
                        .

                    trivy config \
                        --severity HIGH,CRITICAL \
                        --ignorefile "" \
                        --exit-code 1 \
                        --format json \
                        --output "$REPORT_DIR/dockerfile.json" \
                        Dockerfile
                '''
            }
        }
         
                  stage('Terraform Validation') {
            steps {
                sh '''
                    set -eu

                    echo "Checking Terraform environment"

                    command -v terraform
                    command -v bash

                    bash scripts/validate-terraform.sh
                '''
            }
        }

        stage('Terraform Security Scan') {
            steps {
                sh '''
                    set -eu

                    echo "Scanning Terraform configuration"

                    trivy config \
                        --severity HIGH,CRITICAL \
                        --ignorefile "" \
                        --exit-code 0 \
                        --format json \
                        --output "$REPORT_DIR/terraform-security.json" \
                        infrastructure/terraform

                    test -s "$REPORT_DIR/terraform-security.json"

                    echo "Terraform security report generated"
                '''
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

                    docker run -d \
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

        stage('Security Reports') {
            steps {
                sh '''
                    set -eu

                    trivy image \
                        --scanners vuln \
                        --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL \
                        --ignore-unfixed=false \
                        --ignorefile "" \
                        --exit-code 0 \
                        --format json \
                        --output "$REPORT_DIR/vulnerabilities.json" \
                        "$CI_IMAGE"

                    trivy image \
                        --scanners license \
                        --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL \
                        --ignorefile "" \
                        --exit-code 0 \
                        --format json \
                        --output "$REPORT_DIR/licenses.json" \
                        "$CI_IMAGE"

                    trivy image \
                        --format cyclonedx \
                        --exit-code 0 \
                        --output "$REPORT_DIR/sbom.cdx.json" \
                        "$CI_IMAGE"
                '''
            }
        }

        stage('Image Security Gate') {
            steps {
                sh '''
                    set -eu

                    trivy image \
                        --scanners secret \
                        --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL \
                        --ignorefile "" \
                        --exit-code 1 \
                        "$CI_IMAGE"

                    trivy --config trivy.yaml image \
                        --format json \
                        --output "$REPORT_DIR/vulnerability-policy.json" \
                        "$CI_IMAGE"

                    echo "Image security policy passed"
                '''
            }
        }
    }

    post {
        always {
            script {
                if (env.REPORT_DIR) {
                    archiveArtifacts(
                        artifacts: "${env.REPORT_DIR}/*.json",
                        fingerprint: true,
                        allowEmptyArchive: true
                    )
                }
            }
        }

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
