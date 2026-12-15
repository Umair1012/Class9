# Jenkins Pipeline Setup Guide

This guide explains how to set up and run the Jenkins Pipeline for deploying the Flask application to AWS EC2.

## Prerequisites

### On Jenkins Server
- Jenkins installed and running
- Docker installed and accessible by Jenkins user
- SSH client configured
- SSH key pair for EC2 access

### On EC2 Instance
- Docker installed
- SSH access configured
- Security group allows port 5000 (Flask app) inbound
- SSH key pair matches the one on Jenkins

## Step 1: Configure Jenkins

### 1.1 Install Required Plugins
1. Go to **Manage Jenkins** → **Plugin Manager**
2. Search and install:
   - Docker Pipeline
   - SSH Agent
   - Credentials Binding

### 1.2 Add SSH Credentials
1. Go to **Manage Jenkins** → **Manage Credentials**
2. Click **System** → **Global credentials**
3. Click **Add Credentials**
4. Select **SSH Username with private key**
5. Fill in:
   - **ID**: `ec2-ssh-key`
   - **Username**: `ec2-user` (or `ubuntu` for Ubuntu)
   - **Private Key**: Upload your `.pem` file
6. Click **Create**

### 1.3 Add Jenkins User to Docker Group (Optional but Recommended)
```bash
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

## Step 2: Create a New Pipeline Job

1. Click **New Item** on Jenkins dashboard
2. Enter job name: `Flask-Docker-Deploy`
3. Select **Pipeline**
4. Click **OK**

## Step 3: Configure Pipeline

1. Under **Pipeline** section:
   - **Definition**: Select **Pipeline script from SCM**
   - **SCM**: Select **Git**
   - **Repository URL**: `https://github.com/Umair1012/Class9.git`
   - **Branch Specifier**: `*/main`
   - **Script Path**: `Jenkinsfile`

2. Click **Save**

## Step 4: Set Environment Variables

The pipeline uses these environment variables. You can override them:

```groovy
environment {
    DOCKER_IMAGE_NAME = 'flask-mysql-app'
    EC2_HOST = '13.61.9.205'
    EC2_USER = 'ec2-user'
    APP_PORT = '5000'
}
```

## Step 5: Configure SSH Key Path

The pipeline looks for the SSH key at `${SSH_KEY_PATH}` or defaults to `$HOME/.ssh/id_rsa`.

**Option A: Set Jenkins Credential**
1. In Jenkins job configuration
2. Add **Credentials Binding** step if needed
3. Use the SSH key ID from Step 2.2

**Option B: Set Environment Variable**
Add to pipeline:
```groovy
environment {
    SSH_KEY_PATH = credentials('ec2-ssh-key')
}
```

## Step 6: Test Connection to EC2

Before running the pipeline, verify SSH works:

```bash
ssh -i /path/to/key.pem ec2-user@13.61.9.205 "docker ps"
```

## Step 7: Run the Pipeline

1. Click on your job: `Flask-Docker-Deploy`
2. Click **Build Now**
3. Monitor the build in real-time:
   - Click **Build #1** (or latest number)
   - Click **Console Output**

## Pipeline Stages Explained

### 1. **Checkout**
   - Clones the repository from GitHub

### 2. **Build Docker Image**
   - Builds Docker image using the Dockerfile
   - Tags it with build number and "latest"

### 3. **Test Docker Image**
   - Runs the image in test mode to verify it starts correctly
   - Passes dummy environment variables

### 4. **Deploy to EC2**
   - Saves Docker image as tar file
   - Copies it to EC2 instance via SCP
   - Loads the image on EC2
   - Stops any existing container
   - Starts new container with proper environment variables

### 5. **Health Check**
   - Waits for application to be ready
   - Attempts to curl the Flask app
   - Verifies it's responding correctly

## Troubleshooting

### SSH Connection Failed
```
Error: Permission denied (publickey)
```
- Verify SSH key path is correct
- Ensure EC2 instance security group allows SSH (port 22)
- Check key permissions: `chmod 600 key.pem`

### Docker Not Found
```
Error: docker: command not found
```
- Install Docker on Jenkins: `sudo apt install docker.io`
- Add Jenkins user to docker group: `sudo usermod -aG docker jenkins`

### Application Not Responding
- Check EC2 security group allows port 5000
- View logs: `ssh ec2-user@13.61.9.205 "docker logs flask-app"`
- Verify `.env` file exists on EC2

### Port Already in Use
- Kill existing process: `docker stop flask-app && docker rm flask-app`
- Or change `APP_PORT` to different value

## Accessing the Deployed Application

After successful deployment:
- **Home page**: http://13.61.9.205:5000/
- **Database check**: http://13.61.9.205:5000/db-check
- **View logs**: `ssh ec2-user@13.61.9.205 "docker logs flask-app"`

## Environment File on EC2

Create `.env` file on EC2 instance:

```bash
ssh ec2-user@13.61.9.205

# Create .env file
cat > ~/.env << 'EOF'
MYSQL_HOST=your-mysql-host
MYSQL_PORT=3306
MYSQL_USER=flask_user
MYSQL_PASSWORD=your-password
MYSQL_DATABASE=flask_app
EOF
```

## Advanced: Using Docker Registry (Optional)

For production, consider pushing to Docker Hub or AWS ECR:

```groovy
stage('Push to Registry') {
    steps {
        sh '''
            docker login -u ${DOCKER_USERNAME} -p ${DOCKER_PASSWORD}
            docker tag ${DOCKER_IMAGE_NAME}:latest ${DOCKER_USERNAME}/${DOCKER_IMAGE_NAME}:latest
            docker push ${DOCKER_USERNAME}/${DOCKER_IMAGE_NAME}:latest
        '''
    }
}
```

Then update the deploy stage to pull from registry instead of copying tar file.

## Maintenance

### View Build History
- Click on job → **Build History**
- Click on specific build → **Console Output**

### Delete Old Builds
- Job configuration → **Discard old builds**
- Set "Max # of builds to keep"

### Monitor Application Logs
```bash
ssh ec2-user@13.61.9.205 "docker logs -f flask-app"
```

### Restart Application Manually
```bash
ssh ec2-user@13.61.9.205 "docker restart flask-app"
```

## Security Best Practices

1. ✓ Store SSH keys in Jenkins Credentials, not in Jenkinsfile
2. ✓ Use `StrictHostKeyChecking=no` only in isolated environments
3. ✓ Store `.env` with sensitive data on EC2, not in Git
4. ✓ Restrict EC2 security group to specific IPs when possible
5. ✓ Use IAM roles for EC2 instead of hardcoded credentials
6. ✓ Enable Jenkins audit logs for compliance

---

**Need Help?** Check the Jenkins build console output for detailed error messages.
