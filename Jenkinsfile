pipeline {
    agent any

    environment {
        ZAP_URL = 'http://zap:8090'
        TARGET_URL = 'http://jenkins:5000'
    }

    stages {
        stage('Build') {
            steps {
                echo '=== Etapa 1: Build - Preparando entorno e instalando dependencias ==='
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    python -m py_compile app.py
                '''
            }
        }

        stage('Test') {
            steps {
                echo '=== Etapa 2: Test - Ejecutando pruebas unitarias ==='
                sh '''
                    . venv/bin/activate
                    python -m unittest test_app.py
                '''
            }
        }

        stage('Analyze') {
            steps {
                echo '=== Etapa 3: Analyze - Analisis estatico SAST con SonarQube ==='
                script {
                    def scannerHome = tool 'SonarQubeScanner'
                    withSonarQubeEnv('SonarQube') {
                        sh "${scannerHome}/bin/sonar-scanner"
                    }
                }
            }
        }

        stage('Security Test') {
            steps {
                echo '=== Etapa 4: Security Test - SCA (Dependency-Check) y DAST (OWASP ZAP) ==='
                sh 'mkdir -p dependency-check-report zap-report'

                // Analisis SCA de dependencias con OWASP Dependency-Check
                dependencyCheck(
                    additionalArguments: '--format HTML --format XML --out dependency-check-report --disableNvd', odcInstallation: 'Dependency-Check',
                    odcInstallation: 'Dependency-Check'
                )
                dependencyCheckPublisher(pattern: 'dependency-check-report/dependency-check-report.xml')

                // Analisis DAST con OWASP ZAP (levantando app temporalmente para escaneo)
                sh '''
                    . venv/bin/activate
                    nohup python app.py > flask_test.log 2>&1 &
                    APP_PID=$!
                    sleep 4

                    echo "Iniciando Spider en OWASP ZAP..."
                    SCAN_ID=$(curl -s "${ZAP_URL}/JSON/spider/action/scan/?url=${TARGET_URL}" | grep -o '"scan":"[0-9]*"' | cut -d'"' -f4)
                    while true; do
                        STATUS=$(curl -s "${ZAP_URL}/JSON/spider/view/status/?scanId=${SCAN_ID}" | grep -o '"status":"[0-9]*"' | cut -d'"' -f4)
                        echo "Spider progress: ${STATUS}%"
                        [ "$STATUS" = "100" ] && break
                        sleep 2
                    done

                    echo "Iniciando Active Scan en OWASP ZAP..."
                    ASCAN_ID=$(curl -s "${ZAP_URL}/JSON/ascan/action/scan/?url=${TARGET_URL}" | grep -o '"scan":"[0-9]*"' | cut -d'"' -f4)
                    while true; do
                        STATUS=$(curl -s "${ZAP_URL}/JSON/ascan/view/status/?scanId=${ASCAN_ID}" | grep -o '"status":"[0-9]*"' | cut -d'"' -f4)
                        echo "Active Scan progress: ${STATUS}%"
                        [ "$STATUS" = "100" ] && break
                        sleep 5
                    done

                    curl -s "${ZAP_URL}/OTHER/core/other/htmlreport/" -o zap-report/zap_report.html
                    kill $APP_PID || true
                '''
            }
        }

        stage('Deploy') {
            steps {
                echo '=== Etapa 5: Deploy - Desplegando aplicacion en entorno de prueba ==='
                sh '''
                    pkill -f "python app.py" || true
                    . venv/bin/activate
                    JENKINS_NODE_COOKIE=dontKillMe nohup python app.py > flask_deploy.log 2>&1 &
                    sleep 3
                    curl -s "http://localhost:5000/hello?name=TEST"
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'dependency-check-report/*, zap-report/*', allowEmptyArchive: true
        }
    }
}
