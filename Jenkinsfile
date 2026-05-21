pipeline {
    // "any" means run on whatever agent/machine is available
    // In our case that's the Jenkins container itself
    agent any

    // These variables are available in every stage below
    // like environment variables in your terminal
    environment {
        // Your Docker Hub username
        DOCKER_USERNAME = 'naveen1708'
        
        // The name your image will have on Docker Hub
        // Format: username/imagename
        DOCKER_IMAGE = "${DOCKER_USERNAME}/ecommerce-api"
        
        // BUILD_NUMBER is automatic — Jenkins increments it every run
        // So your images are tagged v1, v2, v3... never overwriting each other
        IMAGE_TAG = "v${BUILD_NUMBER}"
        
        // This tells Jenkins to use the credentials you just stored
        // It creates two variables: DOCKER_CREDS_USR and DOCKER_CREDS_PSW
        DOCKER_CREDS = credentials('dockerhub-credentials')
    }

    stages {

        // ── STAGE 1: CHECKOUT ──────────────────────────────────────
        // Jenkins clones your GitHub repo into its workspace
        // A workspace is a temporary folder Jenkins creates for each build
        stage('Checkout') {
            steps {
                // checkout scm means "clone the repo this job is connected to"
                // scm = Source Control Management (your GitHub repo)
                checkout scm
                
                // Print which commit triggered this build
                // useful for debugging — you can trace exactly which push caused a failure
                sh 'echo "Building commit: $(git log -1 --oneline)"'
            }
        }

        // ── STAGE 2: LINT ──────────────────────────────────────────
        // Check code quality BEFORE running tests
        // Why before tests? Messy code is rejected immediately
        // without wasting time running a full test suite
        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install flake8 --quiet
                    echo "Running flake8 linter..."
                    flake8 app/ --max-line-length=100 --statistics
                    echo "Lint passed!"
                '''
            }
        }

        // ── STAGE 3: TEST ──────────────────────────────────────────
        // Run all pytest tests
        // If ANY test fails, this stage fails and pipeline stops
        // Docker build never happens with broken code
        stage('Test') {
            steps {
                sh '''
                    . venv/bin/activate
                    pip install -r requirements.txt --quiet
                    echo "Running tests..."
                    pytest tests/ -v --junitxml=test-results.xml --cov=app --cov-report=xml
                    echo "All tests passed!"
                '''
            }
            post {
                always {
                    // junit publishes test results in Jenkins UI
                    // You'll see a graph of test pass/fail over time
                    junit 'test-results.xml'
                }
            }
        }

        // ── STAGE 4: DOCKER BUILD ──────────────────────────────────
        // Package the app into a Docker image
        // Tagged with the build number so every build is traceable
        stage('Docker Build') {
            steps {
                sh '''
                    echo "Building Docker image..."
                    docker build -t ${DOCKER_IMAGE}:${IMAGE_TAG} .
                    docker tag ${DOCKER_IMAGE}:${IMAGE_TAG} ${DOCKER_IMAGE}:latest
                    echo "Image built: ${DOCKER_IMAGE}:${IMAGE_TAG}"
                '''
            }
        }

        // ── STAGE 5: PUSH TO DOCKER HUB ───────────────────────────
        // Push the image to Docker Hub so any server can pull it
        // This is like "git push" but for Docker images
        stage('Push to Docker Hub') {
            steps {
                sh '''
                    echo "Logging into Docker Hub..."
                    echo ${DOCKER_CREDS_PSW} | docker login -u ${DOCKER_CREDS_USR} --password-stdin
                    
                    echo "Pushing image..."
                    docker push ${DOCKER_IMAGE}:${IMAGE_TAG}
                    docker push ${DOCKER_IMAGE}:latest
                    
                    echo "Successfully pushed ${DOCKER_IMAGE}:${IMAGE_TAG}"
                '''
            }
        }

        // ── STAGE 6: DEPLOY ────────────────────────────────────────
        // Pull the image we just pushed and run it
        // This simulates what happens on a real server
        stage('Deploy') {
            steps {
                sh '''
                    echo "Deploying ${DOCKER_IMAGE}:${IMAGE_TAG}..."
                    
                    // Stop old container if running (|| true means dont fail if it doesnt exist)
                    docker stop ecommerce-app || true
                    docker rm ecommerce-app || true
                    
                    // Run the new version
                    docker run -d \
                        --name ecommerce-app \
                        -p 5000:5000 \
                        --restart unless-stopped \
                        ${DOCKER_IMAGE}:${IMAGE_TAG}
                    
                    // Wait 5 seconds for app to start
                    sleep 5
                    
                    // Health check — if this fails, deployment failed
                    curl -f http://localhost:5000/api/health || exit 1
                    
                    echo "Deployment successful!"
                '''
            }
        }
    }

    // ── POST: ALWAYS RUNS ──────────────────────────────────────────
    // Regardless of success or failure, this block always executes
    post {
        success {
            echo "Pipeline SUCCESS — ${DOCKER_IMAGE}:${IMAGE_TAG} is live"
        }
        failure {
            echo "Pipeline FAILED — check the stage that turned red"
            // Clean up any dangling images to save disk space
            sh 'docker image prune -f || true'
        }
        always {
            // Clean the workspace after every build
            // Prevents old files from previous builds affecting new ones
            cleanWs()
        }
    }
}