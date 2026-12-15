# Jenkins Pipeline Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     Your Development Machine                     │
│                                                                   │
│  $ git push origin main                                          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                      GitHub Repository                           │
│               https://github.com/Umair1012/Class9                │
│                   (Jenkinsfile included)                         │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼ (Webhook or Manual Trigger)
┌─────────────────────────────────────────────────────────────────┐
│                     Jenkins Server                               │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Pipeline Stages:                                          │ │
│  │  1. Checkout - Clone repository                           │ │
│  │  2. Build - Create Docker image                           │ │
│  │  3. Test - Verify image starts correctly                  │ │
│  │  4. Deploy - Transfer to EC2 and start container          │ │
│  │  5. Health Check - Verify app is responding               │ │
│  └────────────────────────────────────────────────────────────┘ │
│                           │                                      │
│                           ▼                                      │
│                  ┌─────────────────┐                             │
│                  │  Docker Daemon  │                             │
│                  │  (Builds image) │                             │
│                  └─────────────────┘                             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           │ (via SSH SCP)
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AWS EC2 Instance                               │
│            http://13.61.9.205:5000/                              │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  EC2 Security Group:                                       │ │
│  │  - Port 22 (SSH) - From Jenkins                            │ │
│  │  - Port 5000 (Flask) - From Your IP                        │ │
│  │  - Port 3306 (MySQL) - If MySQL is here                    │ │
│  └────────────────────────────────────────────────────────────┘ │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  Docker Container: flask-app                               │ │
│  │  ┌──────────────────────────────────────────────────────┐  │ │
│  │  │  Flask Application                                   │  │ │
│  │  │  - Runs on port 5000 (inside container)              │  │ │
│  │  │  - Exposed to 0.0.0.0:5000 (outside container)       │  │ │
│  │  │  - Reads .env for database credentials               │  │ │
│  │  │  - Endpoints:                                        │  │ │
│  │  │    • GET / (Homepage)                                │  │ │
│  │  │    • GET /db-check (Database connectivity check)     │  │ │
│  │  └──────────────────────────────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────────┘ │
│                           │                                      │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  MySQL Database (Optional - could be RDS)                 │ │
│  │  - Connected via environment variables                    │ │
│  │  - flask_app database                                     │ │
│  │  - flask_user account                                     │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                           │
                           │ (HTTP Request)
                           ▼
                  Your Browser / Client
              http://13.61.9.205:5000/
```

## Pipeline Stage Details

### 1️⃣ Checkout
```
GitHub Repository
        ↓
Jenkinsfile + Source Code
        ↓
Jenkins Workspace
```

### 2️⃣ Build Docker Image
```
Dockerfile + app.py + requirements.txt + templates/
        ↓
docker build -t flask-mysql-app:5 .
        ↓
Image ID: sha256:abc123...
Tags: flask-mysql-app:5, flask-mysql-app:latest
```

### 3️⃣ Test Docker Image
```
Docker Image
        ↓
docker run --rm flask-mysql-app:5
        ↓
Container starts and responds
        ↓
✓ Image is valid, can be deployed
```

### 4️⃣ Deploy to EC2
```
Step 1: Save Image to Tar
  docker save flask-mysql-app:5 > /tmp/app.tar

Step 2: Copy to EC2 (via SCP + SSH)
  scp /tmp/app.tar ec2-user@13.61.9.205:/tmp/

Step 3: Load Image on EC2
  docker load < /tmp/app.tar

Step 4: Stop Old Container
  docker stop flask-app

Step 5: Start New Container
  docker run -d \
    --name flask-app \
    --restart unless-stopped \
    --env-file ~/.env \
    -p 5000:5000 \
    flask-mysql-app:5
```

### 5️⃣ Health Check
```
Wait 3 seconds
        ↓
curl http://13.61.9.205:5000/
        ↓
Success? (HTTP 200)
        ↓
✓ Deployment Complete!
```

## Data Flow During Request

```
User Browser
     │
     │ GET http://13.61.9.205:5000/
     │
     ▼
EC2 Security Group
     │
     ├─ Port 5000? ✓
     │
     ▼
Docker Container Port Mapping
     │
     ├─ 0.0.0.0:5000 → Container:5000
     │
     ▼
Flask Application (Inside Container)
     │
     ├─ app.run(host='0.0.0.0', port=5000)
     │
     ▼
Route Handler
     │
     ├─ @app.get('/') → render_template('index.html')
     │ OR
     └─ @app.get('/db-check') → database_connection() → JSON response
     │
     ▼
HTTP Response
     │
     ▼
User Browser
```

## Environment & Configuration

### Jenkins Server Environment Variables
```groovy
DOCKER_IMAGE_NAME = 'flask-mysql-app'
DOCKER_IMAGE_TAG = "5"              // Build number
EC2_HOST = '13.61.9.205'
EC2_USER = 'ec2-user'
APP_PORT = '5000'
CONTAINER_NAME = 'flask-app'
```

### EC2 Instance ~/.env File
```env
MYSQL_HOST=your-db-host.rds.amazonaws.com
MYSQL_PORT=3306
MYSQL_USER=flask_user
MYSQL_PASSWORD=secure-password-here
MYSQL_DATABASE=flask_app
```

### Dockerfile Build Args
```
Base: python:3.12-slim
Working Directory: /app
Exposed Port: 5000
User: app (non-root)
```

## Deployment Timeline

```
13:00:00 - Developer pushes code
13:00:05 - GitHub webhook triggers Jenkins
13:00:10 - Checkout starts
13:00:20 - Docker build starts
13:00:45 - Docker build completes
13:00:50 - Test stage starts
13:01:00 - Deploy stage starts
13:01:30 - SCP transfer completes
13:01:40 - Container starts on EC2
13:01:45 - Health check passes
13:01:50 - ✓ Pipeline complete!

Total: ~50 seconds
```

## Failure Recovery

```
Build Fails
     ↓
Jenkins:
  - Sends notification
  - Keeps workspace for debugging
  - Logs written to console
     ↓
Developer:
  - Checks console output
  - Fixes code
  - Pushes new commit
     ↓
Pipeline restarts automatically
```

## Rollback Strategy

If new deployment breaks the app:

```bash
# View previous images
ssh ec2-user@13.61.9.205 "docker images"

# Stop current container
ssh ec2-user@13.61.9.205 "docker stop flask-app"

# Start previous version
ssh ec2-user@13.61.9.205 "docker run -d \
  --name flask-app \
  --restart unless-stopped \
  --env-file ~/.env \
  -p 5000:5000 \
  flask-mysql-app:4"  # Previous build number
```

## Security Architecture

```
Jenkins Server
├─ Credentials Storage
│  └─ SSH Key (encrypted)
│     └─ Only used for EC2 auth
│
EC2 Instance
├─ Security Group
│  ├─ Inbound: SSH (22) from Jenkins only
│  ├─ Inbound: HTTP (5000) from public/your IP
│  └─ Outbound: All (or restricted to needed services)
│
├─ .env File
│  ├─ NOT in Git
│  ├─ NOT in Docker image
│  └─ Mounted via --env-file at runtime
│
└─ Container
   ├─ Runs as non-root user (app)
   ├─ Read-only filesystem where possible
   └─ Environment variables from .env
```

## Comparison: Different Deployment Options

```
┌─────────────────┬──────────────┬──────────────┬──────────────┐
│ Option          │ Setup Time   │ Complexity   │ Best For     │
├─────────────────┼──────────────┼──────────────┼──────────────┤
│ This Pipeline   │ 10-15 min    │ Simple       │ Teams        │
│ (Jenkinsfile)   │              │              │              │
├─────────────────┼──────────────┼──────────────┼──────────────┤
│ Manual SSH      │ 5 min        │ Very Simple  │ Testing      │
│ Deployment      │              │              │              │
├─────────────────┼──────────────┼──────────────┼──────────────┤
│ Docker Registry │ 30-45 min    │ Medium       │ Production   │
│ (Hub/ECR)       │              │              │              │
├─────────────────┼──────────────┼──────────────┼──────────────┤
│ Kubernetes      │ 2+ hours     │ Complex      │ Enterprise   │
│ (EKS/GKE)       │              │              │              │
└─────────────────┴──────────────┴──────────────┴──────────────┘
```

---

**You are here:** Simple Jenkins Pipeline ✓
