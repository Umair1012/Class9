pipeline {
    agent any

    triggers {
        githubPush()
    }
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    environment {
        DOCKER_USER = 'your-dockerhub-username'
        IMAGE_NAME = 'flask-mysql-app'
        IMAGE_TAG = "${BUILD_NUMBER}"
        CONTAINER_NAME = 'flask-app'
        APP_PORT = '5000'
    }

    stages {

        // Stage 1: Clone GitHub Repository
        stage('Clone Repository') {
            steps {
                echo 'Cloning GitHub Repository...'

                git branch: 'main',
                    url: 'https://github.com/Umair1012/Class9.git'
            }
        }

        // Stage 2: Build Docker Image
        stage('Build Docker Image') {
            steps {
                echo 'Building Docker Image...'

                sh '''
                    docker build -t $DOCKER_USER/$IMAGE_NAME:$IMAGE_TAG .
                '''
            }
        }

        // Stage 3: Tag Docker Image
        stage('Tag Docker Image') {
            steps {
                echo 'Tagging Docker Image...'

                sh '''
                    docker tag $DOCKER_USER/$IMAGE_NAME:$IMAGE_TAG $DOCKER_USER/$IMAGE_NAME:latest
                '''
            }
        }

        // Stage 4: Test Docker Image
        stage('Test Docker Image') {
            steps {
                echo 'Testing Docker Image...'

                sh '''
                    docker run --rm $DOCKER_USER/$IMAGE_NAME:$IMAGE_TAG python -m py_compile app.py
                '''
            }
        }

        // Stage 5: Login and Push to Docker Hub
        stage('Push to Docker Hub') {
            steps {
                echo 'Pushing Docker Image to Docker Hub...'

                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'USERNAME',
                    passwordVariable: 'PASSWORD'
                )]) {
                    sh '''
                        set +x
                        export DOCKER_CONFIG=$(mktemp -d)
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT

                        echo "$PASSWORD" | docker login -u "$USERNAME" --password-stdin

                        docker push $DOCKER_USER/$IMAGE_NAME:$IMAGE_TAG

                        docker push $DOCKER_USER/$IMAGE_NAME:latest
                    '''
                }
            }
        }

        // Stage 6: Remove Old Container
        stage('Remove Old Container') {
            steps {
                echo 'Removing Old Container...'

                sh '''
                    docker stop $CONTAINER_NAME || true
                    docker rm $CONTAINER_NAME || true
                '''
            }
        }

        // Stage 7: Run New Container
        stage('Run Docker Container') {
            steps {
                echo 'Running New Docker Container...'

                sh '''
                    docker run -d \
                        --name $CONTAINER_NAME \
                        --restart unless-stopped \
                        --env-file /etc/flask-app/.env \
                        -p $APP_PORT:5000 \
                        $DOCKER_USER/$IMAGE_NAME:$IMAGE_TAG
                '''
            }
        }

        // Stage 8: Remove Local Docker Image Tags
        stage('Remove Local Docker Image') {
            steps {
                echo 'Removing Local Docker Image Tags...'

                sh '''
                    docker rmi -f $DOCKER_USER/$IMAGE_NAME:$IMAGE_TAG
                    docker rmi -f $DOCKER_USER/$IMAGE_NAME:latest
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline Completed Successfully!'
            echo 'Application is deployed on port 5000'
        }

        failure {
            echo 'Pipeline Failed! Check Jenkins Console Output.'
        }
    }
}
