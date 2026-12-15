# Jenkins Pipeline Quick Start

## What's Included

This project includes two Jenkins Pipelines for deploying your Flask application:

1. **Jenkinsfile** - Full-featured pipeline with health checks and detailed logging
2. **Jenkinsfile.simple** - Minimal pipeline for quick setup

## Quick Setup (5 minutes)

### 1. On Jenkins Server

```bash
# Install Docker (if not already installed)
sudo apt install docker.io -y
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

### 2. Add SSH Credentials in Jenkins

1. **Manage Jenkins** → **Manage Credentials** → **System** → **Global credentials** → **Add Credentials**
2. Choose **SSH Username with private key**
3. Username: `ec2-user` (or `ubuntu`)
4. Add your `.pem` key
5. ID: `ec2-ssh-key`

### 3. Create New Pipeline Job

1. Click **New Item** → Enter name: `Flask-Deploy`
2. Select **Pipeline**
3. Under **Pipeline**:
   - Definition: **Pipeline script from SCM**
   - SCM: **Git**
   - Repository URL: `https://github.com/Umair1012/Class9.git`
   - Script Path: `Jenkinsfile` (or `Jenkinsfile.simple`)

### 4. Run!

Click **Build Now** and watch the magic happen!

## Pipeline Flow

```
Checkout Repository
        ↓
   Build Docker Image
        ↓
   Test Docker Image
        ↓
   Deploy to EC2
        ↓
   Health Check
        ↓
   Success! ✓
```

## Verify Deployment

```bash
# Check if running
curl http://13.61.9.205:5000/

# View logs
ssh ec2-user@13.61.9.205 "docker logs flask-app"

# List containers
ssh ec2-user@13.61.9.205 "docker ps"
```

## Environment Setup on EC2

```bash
ssh ec2-user@13.61.9.205

# Create .env file with database credentials
cat > ~/.env << 'EOF'
MYSQL_HOST=your-db-host
MYSQL_PORT=3306
MYSQL_USER=flask_user
MYSQL_PASSWORD=your-password
MYSQL_DATABASE=flask_app
EOF
```

## Common Commands

| Task | Command |
|------|---------|
| View build logs | Jenkins UI → Click Build # → Console Output |
| Check app status | `curl http://13.61.9.205:5000/` |
| Check DB connection | `curl http://13.61.9.205:5000/db-check` |
| View container logs | `ssh ec2-user@13.61.9.205 "docker logs flask-app"` |
| Restart app | `ssh ec2-user@13.61.9.205 "docker restart flask-app"` |
| Stop app | `ssh ec2-user@13.61.9.205 "docker stop flask-app"` |

## Troubleshooting

| Problem | Solution |
|---------|----------|
| SSH Permission Denied | Check SSH key path and EC2 security group allows port 22 |
| Docker command not found | Install Docker on Jenkins: `sudo apt install docker.io -y` |
| Application not responding | Check port 5000 in EC2 security group, view logs |
| Container won't start | SSH to EC2 and check: `docker logs flask-app` |

## Full Documentation

See **JENKINS_SETUP.md** for detailed setup and troubleshooting.

## Key Features

✓ Automatically builds Docker image  
✓ Tests image before deployment  
✓ Deploys to EC2 via SSH  
✓ Health checks after deployment  
✓ Automatic container restart  
✓ Detailed logging and error reporting  
✓ Automatic cleanup of old images  

## Next Steps

1. ✅ Create `.env` file on EC2 with database credentials
2. ✅ Test SSH connection: `ssh -i key.pem ec2-user@13.61.9.205`
3. ✅ Verify Docker is installed on EC2: `ssh ec2-user@13.61.9.205 "docker --version"`
4. ✅ Click "Build Now" on your Jenkins job
5. ✅ Monitor the console output

---

**Flask App** runs at: **http://13.61.9.205:5000/**  
**Jenkins** typically runs at: **http://[jenkins-ip]:8080/**
