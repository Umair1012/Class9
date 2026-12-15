# Jenkins Pipeline - Quick Reference Card

## 🎯 At a Glance

| Aspect | Details |
|--------|---------|
| **Flask App URL** | http://13.61.9.205:5000/ |
| **EC2 IP** | 13.61.9.205 |
| **EC2 User** | ec2-user |
| **Flask Port** | 5000 |
| **Pipeline Time** | ~55 seconds |
| **Trigger** | GitHub push (or manual "Build Now") |
| **Status** | ✓ Ready to Deploy |

## 📁 Files Created

### Must Use
```
Jenkinsfile ...................... Main CI/CD pipeline (5-stage)
  └─ Build → Test → Deploy → Health Check
```

### Nice to Have
```
Jenkinsfile.simple ............... Simpler 3-stage alternative
  └─ Build → Deploy → Test
```

### Documentation (Pick One per Need)
```
JENKINS_QUICKSTART.md ............ 5-minute setup (⭐ START HERE)
JENKINS_SETUP.md ................. 15-minute detailed guide
ARCHITECTURE.md .................. System design & diagrams
CHECKLIST.md ..................... 8-phase implementation plan
PIPELINE_SUMMARY.md .............. Complete package overview
JENKINS_README.txt ............... This quick reference
```

## ⚡ 3-Minute Setup

```bash
# 1. On Jenkins Server
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins

# 2. In Jenkins UI: Manage Jenkins → Manage Credentials
#    Add SSH key (ID: ec2-ssh-key)

# 3. In Jenkins UI: New Item → Pipeline
#    Repository: https://github.com/Umair1012/Class9.git
#    Script Path: Jenkinsfile

# 4. Click "Build Now"
```

## 🔄 Pipeline Stages

```
Stage 1: Checkout
  └─ git clone https://github.com/Umair1012/Class9.git

Stage 2: Build
  └─ docker build -t flask-mysql-app:5 .

Stage 3: Test
  └─ docker run --rm flask-mysql-app:5

Stage 4: Deploy
  └─ scp → docker load → docker run

Stage 5: Health Check
  └─ curl http://13.61.9.205:5000/
```

## 🛠️ Top Commands

### Setup & Testing
```bash
# Test SSH
ssh -i key.pem ec2-user@13.61.9.205 "docker ps"

# Verify app is running
curl http://13.61.9.205:5000/

# Check database connection
curl http://13.61.9.205:5000/db-check

# View app logs
ssh ec2-user@13.61.9.205 "docker logs flask-app"
```

### Troubleshooting
```bash
# Restart app
ssh ec2-user@13.61.9.205 "docker restart flask-app"

# Stop app
ssh ec2-user@13.61.9.205 "docker stop flask-app"

# Check container status
ssh ec2-user@13.61.9.205 "docker ps | grep flask-app"

# View .env file
ssh ec2-user@13.61.9.205 "cat ~/.env"
```

### Jenkins
```bash
# View build logs
# Jenkins UI → Flask-Docker-Deploy → Build # → Console Output

# Restart Jenkins
sudo systemctl restart jenkins

# Check Docker
docker --version
```

## ✓ Pre-Deployment Checklist

- [ ] Jenkins installed and running
- [ ] Docker installed on Jenkins server
- [ ] SSH key pair for EC2 downloaded
- [ ] EC2 security group allows ports 22 & 5000
- [ ] .env file created on EC2 with DB credentials
- [ ] SSH connection works: `ssh -i key.pem ec2-user@13.61.9.205`

## 📊 Architecture at a Glance

```
Your Machine
    ↓ (git push)
GitHub Repository
    ↓ (webhook)
Jenkins Server
    ├─ Checkout code
    ├─ Build Docker image
    ├─ Test image
    ├─ Deploy to EC2
    └─ Health check
         ↓ (SSH/SCP)
    EC2 Instance (13.61.9.205)
         ↓ (HTTP)
    Browser: http://13.61.9.205:5000/
```

## 🔐 Security Essentials

| Item | Status |
|------|--------|
| SSH keys in Git? | ❌ NO (in Jenkins Credentials) |
| .env in Git? | ❌ NO (on EC2 only) |
| Secrets in Jenkinsfile? | ❌ NO |
| Container runs as root? | ❌ NO (runs as 'app' user) |
| EC2 firewall configured? | ✅ YES (ports 22, 5000) |

## 🆘 Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| `ssh: command not found` | Install: `apt install openssh-client` |
| `docker: command not found` | Install: `apt install docker.io && usermod -aG docker jenkins` |
| `Permission denied (publickey)` | Check key path, verify security group allows port 22 |
| `connection refused on port 5000` | Check EC2 security group allows inbound port 5000 |
| `MySQL connection failed` | Verify .env file exists and has correct credentials |
| `container already in use` | Run: `docker stop flask-app && docker rm flask-app` |

## 📈 Expected Timeline

```
Time    Event
─────────────────────────────────
 0s     You click "Build Now"
 5s     Repository cloned
20s     Docker image built
30s     Image tested
45s     Image deployed to EC2
50s     Health check passes
55s     ✓ Pipeline complete!
```

## 🎓 Next Steps

1. **Now** - Read JENKINS_QUICKSTART.md (5 min)
2. **Next** - Follow CHECKLIST.md Phase 1-5 (20 min)
3. **Then** - Set up GitHub webhook (5 min)
4. **Finally** - Push code and watch it auto-deploy

## 📞 Support

| Need | Resource |
|------|----------|
| Quick setup | JENKINS_QUICKSTART.md |
| Step-by-step | JENKINS_SETUP.md |
| System design | ARCHITECTURE.md |
| Implementation | CHECKLIST.md |
| Troubleshooting | JENKINS_SETUP.md → Troubleshooting |

## ⭐ Key Numbers

| Metric | Value |
|--------|-------|
| Build stages | 5 |
| Deployment time | ~55 seconds |
| Flask app port | 5000 |
| EC2 instance | 13.61.9.205 |
| Jenkins plugins needed | 1-2 (Docker, SSH) |
| SSH credentials needed | 1 (EC2 key) |
| Environment variables needed | ~10 (in .env on EC2) |

## 💡 Pro Tips

- **Tip 1**: Keep EC2 security group as restrictive as possible
- **Tip 2**: Store .env locally, never commit to Git
- **Tip 3**: Test SSH connection before creating Jenkins job
- **Tip 4**: Use `docker logs flask-app` for debugging
- **Tip 5**: Pipeline can be manually triggered anytime (no code change needed)

## 🚀 You're Ready!

All files are prepared. Pick one:

**Option A: Quick Start (10 min)**
→ Read JENKINS_QUICKSTART.md → Implement Phase 1-5 → Done!

**Option B: Thorough Setup (30 min)**
→ Read JENKINS_SETUP.md → Follow CHECKLIST.md → Done!

**Option C: Deep Understanding (45 min)**
→ Read all documentation → Implement → Done!

---

**Current Status**: ✅ All files created, ready for deployment!

**Next Action**: Read JENKINS_QUICKSTART.md
