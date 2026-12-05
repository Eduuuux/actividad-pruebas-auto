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
                
                dependencyCheck(
                    additionalArguments: '--scan . --format HTML --format XML --out dependency-check-report --nvdApiKey 0B18C0EC-1401-4395-8C94-1D34A0CDB970',
                    odcInstallation: 'Dependency-Check'
                )
                dependencyCheckPublisher pattern: 'dependency-check-report/dependency-check-report.xml'

                sh '''
                    . venv/bin/activate
                    nohup python app.py > app.log 2>&1 &
                    APP_PID=$!
                    sleep 4

                    echo "Iniciando Spider en OWASP ZAP..."
                    SCAN_ID=$(curl -s "http://zap:8090/JSON/spider/action/scan/?url=http://jenkins:5000" | grep -o '"scan":"[0-9]*"' | cut -d'"' -f4)
                    if [ -z "$SCAN_ID" ]; then
                        echo "ERROR: OWASP ZAP no responde en http://zap:8090"
                        kill $APP_PID || true
                        exit 1
                    fi

                    while true; do
                        STATUS=$(curl -s "http://zap:8090/JSON/spider/view/status/?scanId=$SCAN_ID" | grep -o '"status":"[0-9]*"' | cut -d'"' -f4)
                        echo "Spider progress: ${STATUS}%"
                        [ "$STATUS" = "100" ] && break
                        sleep 2
                    done

                    echo "Iniciando Active Scan en OWASP ZAP..."
                    ASCAN_ID=$(curl -s "http://zap:8090/JSON/ascan/action/scan/?url=http://jenkins:5000" | grep -o '"scan":"[0-9]*"' | cut -d'"' -f4)
                    while true; do
                        ASTATUS=$(curl -s "http://zap:8090/JSON/ascan/view/status/?scanId=$ASCAN_ID" | grep -o '"status":"[0-9]*"' | cut -d'"' -f4)
                        echo "Active Scan progress: ${ASTATUS}%"
                        [ "$ASTATUS" = "100" ] && break
                        sleep 3
                    done

                    curl -s "http://zap:8090/OTHER/core/other/htmlreport/" -o zap-report/zap-report.html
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
