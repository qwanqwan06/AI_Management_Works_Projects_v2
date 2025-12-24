pipeline {
    agent any

    environment {
        // Tận dụng lại credential cũ của bạn
        DOCKER_CRED = credentials('dockerhub-credentials')
        
        // --- CẤU HÌNH RIÊNG CHO AI PROJECT ---
        IMAGE_NAME = 'wan066/project-manager-ai' 
        
        // Tạo một Deploy Hook mới trên Render cho service AI này
        RENDER_HOOK_URL = credentials('render-deploy-hook-ai') 
        
        // Versioning
        TAG_VER = "v${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout Code') {
            steps {
                checkout([$class: 'GitSCM',
                        branches: [[name: '*/main']], 
                        userRemoteConfigs: [[
                            // Thay đổi URL git của repo AI
                            url: 'git@github.com:qwanqwan06/AI_Management_Works_Projects_v2.git', 
                            credentialsId: 'github-ssh-key'
                        ]]
                ])
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    echo '🔨 Building AI Docker Image...'
                    // Build 2 tag: Version cụ thể & Latest
                    bat "docker build -t ${IMAGE_NAME}:${TAG_VER} -t ${IMAGE_NAME}:latest ."
                }
            }
        }

        stage('Push to Docker Hub') {
            steps {
                script {
                    echo '☁️ Pushing to Docker Hub...'
                    docker.withRegistry('https://index.docker.io/v1/', 'dockerhub-credentials') {
                        docker.image("${IMAGE_NAME}:${TAG_VER}").push()
                        docker.image("${IMAGE_NAME}:latest").push()
                    }
                }
            }
        }

        stage('Trigger Render Deploy') {
            steps {
                script {
                    echo '🚀 Triggering Render...'
                    // Gọi hook để Render pull image mới về 
                    bat "curl -X POST \"${RENDER_HOOK_URL}\""
                }
            }
        }
    }

    // --- PHẦN XỬ LÝ SAU KHI CHẠY (POST ACTIONS) ---
    post {
        // 1. Luôn chạy để dọn dẹp (Ưu tiên hàng đầu)
        always {
            script {
                echo '🧹 Deep Cleaning Docker Resources...'
                // Xóa image AI vừa build để không tốn ổ cứng
                bat "docker rmi ${IMAGE_NAME}:${TAG_VER} || exit 0"
                bat "docker rmi ${IMAGE_NAME}:latest || exit 0"
                
                // Xóa cache hệ thống triệt để
                bat "docker system prune -af"
            }
        }

        // 2. Chạy khi thành công
        success {
            script {
                echo '✅ SUCCESS: AI Service has been deployed to Render!'
                echo "👉 Version: ${TAG_VER}"
            }
        }

        // 3. Chạy khi thất bại
        failure {
            script {
                echo '❌ FAILURE: Something went wrong during deployment.'
                echo '👉 Please check the Console Output for details.'
            }
        }
    }
}