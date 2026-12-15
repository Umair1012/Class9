# Jenkins Pipeline - Implementation Checklist

Complete each step in order. ✓ = Done

## Phase 1: Pre-Deployment Setup (Before creating Jenkins job)

### On Your Jenkins Server
- [ ] Jenkins is installed and running
- [ ] Docker is installed: `docker --version`
- [ ] Jenkins user can run Docker: `sudo usermod -aG docker jenkins && sudo systemctl restart jenkins`
- [ ] SSH client is available: `which ssh`
- [ ] SSH key pair for EC2 is downloaded (e.g., `my-key.pem`)

### On Your EC2 Instance (13.61.9.205)
- [ ] Docker is installed: `ssh ec2-user@13.61.9.205 "docker --version"`
- [ ] Security group allows:
  - [ ] Port 22 (SSH) from Jenkins server IP
  - [ ] Port 5000 (HTTP) from your IP or 0.0.0.0
  - [ ] Port 3306 (MySQL) if database is on same instance
- [ ] SSH access works: `ssh -i my-key.pem ec2-user@13.61.9.205 "ls -la"`
- [ ] .env file is created with database credentials:
  ```bash
  ssh ec2-user@13.61.9.205 "cat ~/.env"
  ```
  Should show:
  ```env
  MYSQL_HOST=localhost
  MYSQL_PORT=3306
  MYSQL_USER=flask_user
  MYSQL_PASSWORD=your-password
  MYSQL_DATABASE=flask_app
  ```

## Phase 2: Jenkins Configuration

### Add SSH Credentials
- [ ] Go to Jenkins → **Manage Jenkins** → **Manage Credentials**
- [ ] Click **System** → **Global credentials** → **Add Credentials**
- [ ] Select **SSH Username with private key**
- [ ] Fill in:
  - ID: `ec2-ssh-key`
  - Username: `ec2-user`
  - Private key: Upload/paste your `.pem` file
- [ ] Click **Create**
- [ ] Verify it works (we'll test in Phase 3)

### Create Pipeline Job
- [ ] Go to Jenkins Dashboard
- [ ] Click **New Item**
- [ ] Name: `Flask-Docker-Deploy`
- [ ] Select **Pipeline**
- [ ] Click **OK**

### Configure Pipeline Source
- [ ] In job configuration, scroll to **Pipeline** section
- [ ] Under **Definition**, select **Pipeline script from SCM**
- [ ] Under **SCM**, select **Git**
- [ ] Fill in:
  - Repository URL: `https://github.com/Umair1012/Class9.git`
  - Branch Specifier: `*/main`
  - Script Path: `Jenkinsfile`
- [ ] Click **Save**

## Phase 3: Verification Before First Run

### Test SSH Connection from Jenkins
```bash
# Run this on Jenkins server
ssh -o StrictHostKeyChecking=no \
    -i /path/to/my-key.pem \
    ec2-user@13.61.9.205 \
    "echo 'SSH connection successful!' && docker ps"
```
- [ ] Command succeeds and shows Docker containers

### Verify Git Repository
```bash
# On Jenkins server
cd /var/lib/jenkins/workspace/Flask-Docker-Deploy
git log --oneline | head -1
```
- [ ] Should show latest commit

### Verify Files Are Present
```bash
cd /var/lib/jenkins/workspace/Flask-Docker-Deploy
ls -la | grep -E "Dockerfile|Jenkinsfile|app.py|requirements.txt"
```
- [ ] All files are present:
  - Dockerfile ✓
  - Jenkinsfile ✓
  - app.py ✓
  - requirements.txt ✓

## Phase 4: First Pipeline Run

### Manual Trigger
- [ ] Go to Jenkins job: `Flask-Docker-Deploy`
- [ ] Click **Build Now**
- [ ] Watch the console output in real-time

### Monitor Build
- [ ] Click the **Build #1** (latest number)
- [ ] Click **Console Output**
- [ ] Expected output sequence:
  ```
  ===== Cloning Repository =====
  Cloning into workspace...
  
  ===== Building Docker Image =====
  Step 1/N : FROM python:3.12-slim
  ...
  Successfully tagged flask-mysql-app:1
  
  ===== Testing Docker Image =====
  ...
  
  ===== Deploying to EC2 =====
  ...
  
  ===== Running Health Check =====
  ✓ Application is running and responding
  
  ===== Cleaning up =====
  ...
  ```

### Common Issues During First Run

| Issue | Solution |
|-------|----------|
| "docker: command not found" | Restart Jenkins: `sudo systemctl restart jenkins` |
| "Permission denied (publickey)" | Verify SSH key path and EC2 security group |
| "MYSQL environment variables required" | The pipeline passes dummy values in test stage; this is OK |
| "Application failed to respond" | Check EC2 security group allows port 5000 |
| "curl: (7) Failed to connect" | Wait 30 seconds and check logs: `ssh ec2-user@13.61.9.205 "docker logs flask-app"` |

## Phase 5: Verification After First Run

### Check Build Status
- [ ] Jenkins shows **blue ball** (success) or **red ball** (failure)
- [ ] If green, proceed. If red, check console output.

### Verify Application is Running
```bash
curl http://13.61.9.205:5000/
```
- [ ] Returns HTML page (or similar response)

### Check Database Connection
```bash
curl http://13.61.9.205:5000/db-check
```
- [ ] If database is configured:
  - [ ] Returns `{"status":"ok","message":"Connected to MySQL"}`
- [ ] If database not configured:
  - [ ] Returns error message (this is OK for testing)

### View Deployed Container
```bash
ssh ec2-user@13.61.9.205 "docker ps | grep flask-app"
```
- [ ] Shows running container:
  ```
  abc123...  flask-mysql-app:1  python app.py  ...  5000->5000/tcp
  ```

### View Container Logs
```bash
ssh ec2-user@13.61.9.205 "docker logs flask-app"
```
- [ ] Should show Flask startup message:
  ```
   * Running on http://0.0.0.0:5000
  ```

## Phase 6: Configure Auto-Triggering (Optional but Recommended)

### GitHub Webhook Setup
- [ ] Go to GitHub repo: `https://github.com/Umair1012/Class9`
- [ ] Settings → Webhooks → **Add webhook**
- [ ] Fill in:
  - Payload URL: `http://[jenkins-ip]:8080/github-webhook/`
  - Content type: `application/json`
  - Which events: Select "Push events"
- [ ] Click **Add webhook**
- [ ] Green checkmark should appear

### Jenkins GitHub Integration
- [ ] Go to Jenkins job → **Configure**
- [ ] Check: **GitHub hook trigger for GITScm polling**
- [ ] Click **Save**

### Test Auto-Trigger
- [ ] Edit this repository's README.md locally
- [ ] Add a character, save, and push:
  ```bash
  git add README.md
  git commit -m "Test webhook"
  git push origin main
  ```
- [ ] Go to Jenkins UI
- [ ] Should see new build started automatically
- [ ] Check console output confirms it ran

## Phase 7: Ongoing Maintenance

### Weekly Tasks
- [ ] [ ] Check pipeline runs successfully: `# Check Jenkins Dashboard`
- [ ] [ ] Review application logs: `ssh ec2-user@13.61.9.205 "docker logs flask-app"`
- [ ] [ ] Test application: `curl http://13.61.9.205:5000/`

### After Each Code Change
- [ ] [ ] Code is committed and pushed to `main` branch
- [ ] [ ] Pipeline auto-triggers (or manually trigger if webhook not set up)
- [ ] [ ] Pipeline completes successfully (blue ball in Jenkins)
- [ ] [ ] Application responds at: `http://13.61.9.205:5000/`

### Troubleshooting Commands
```bash
# View all builds
cd /var/lib/jenkins/jobs/Flask-Docker-Deploy/builds

# View latest build log
tail -100 /var/lib/jenkins/jobs/Flask-Docker-Deploy/builds/lastStableBuild/log

# Stop application
ssh ec2-user@13.61.9.205 "docker stop flask-app"

# View all containers (including stopped)
ssh ec2-user@13.61.9.205 "docker ps -a"

# Remove old containers
ssh ec2-user@13.61.9.205 "docker rm $(docker ps -a -q)"

# View system info
ssh ec2-user@13.61.9.205 "uname -a && docker --version"
```

## Phase 8: Production Hardening (Optional)

- [ ] Enable Jenkins security:
  - [ ] Manage Jenkins → Security → Global Security
  - [ ] Enable authentication
  - [ ] Set authorization strategy

- [ ] Add build history limit:
  - [ ] Job → Configure
  - [ ] Check "Discard old builds"
  - [ ] Keep last 10 builds

- [ ] Add email notifications:
  - [ ] Job → Configure
  - [ ] Add "Post-build Actions"
  - [ ] Email on failure

- [ ] Use Docker Registry (GitHub Container Registry, Docker Hub, or AWS ECR):
  - [ ] Instead of copying tar file, push to registry
  - [ ] Pull image on EC2
  - [ ] See advanced section in JENKINS_SETUP.md

## Completed! ✓

Your Jenkins Pipeline is now:
- ✓ Building Docker images
- ✓ Deploying to AWS EC2
- ✓ Running Flask application on port 5000
- ✓ Performing health checks
- ✓ Available at http://13.61.9.205:5000/

## Quick Reference

| Item | Location |
|------|----------|
| Jenkinsfile | `/workspaces/Class9/Jenkinsfile` |
| Flask App | `http://13.61.9.205:5000/` |
| Database Endpoint | `http://13.61.9.205:5000/db-check` |
| Jenkins Dashboard | `http://[jenkins-ip]:8080/job/Flask-Docker-Deploy/` |
| EC2 Container Logs | `ssh ec2-user@13.61.9.205 "docker logs flask-app"` |
| Setup Guide | `JENKINS_SETUP.md` |
| Architecture Diagram | `ARCHITECTURE.md` |
| Quick Start | `JENKINS_QUICKSTART.md` |

---

**Need Help?** 
- Check JENKINS_SETUP.md for detailed troubleshooting
- Read ARCHITECTURE.md to understand the system design
- View pipeline console output for specific error messages
