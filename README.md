# Flask and MySQL Application

A simple Flask application running on port `5000` with a MySQL connectivity
check.

## Endpoints

- `GET /` returns a basic application status.
- `GET /db-check` verifies the connection to MySQL. It returns HTTP `200` when
  successful and `503` when the database is unavailable or misconfigured.

## Run locally

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install Flask and the other Python dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Copy the environment template and enter your MySQL settings:

   ```bash
   cp .env.example .env
   nano .env
   ```

4. Start the application:

   ```bash
   python app.py
   ```

5. Test it:

   ```bash
   curl http://localhost:5000/
   curl http://localhost:5000/db-check
   ```

## Run with Jenkins

Create a Jenkins Pipeline job that uses the repository's `Jenkinsfile`. The
pipeline clones the `main` branch, creates a Python virtual environment,
installs `requirements.txt`, and starts the Flask application on port `5000`
without building a Docker image.

The Jenkins agent must have Python 3, the Python `venv` module, and `curl`
installed. Each successful run restarts the application process and writes its
output to `app.log`. Database-backed requests require the Jenkins agent to have
the `MYSQL_*` variables configured; the home page can run without a database.
Jenkins remains available at `http://13.60.17.235:8080/`, while the Flask app is
available at `http://13.60.17.235:5000/`. Allow TCP port `5000` in the EC2
security group.

## Run on an EC2 instance

These steps use Amazon Linux 2023. Commands for Ubuntu are noted where they
differ.

### 1. Launch and connect to EC2

1. Launch an EC2 instance.
2. In its security group, allow:
   - SSH on TCP port `22` from your IP address.
   - Custom TCP port `5000` from the IP addresses that should access the app.
3. Connect to the instance:

   ```bash
   ssh -i /path/to/your-key.pem ec2-user@YOUR_EC2_PUBLIC_IP
   ```

   Use `ubuntu` instead of `ec2-user` for an Ubuntu EC2 instance.

### 2. Install system packages

On Amazon Linux 2023:

```bash
sudo dnf update -y
sudo dnf install -y git python3 python3-pip
```

On Ubuntu:

```bash
sudo apt update
sudo apt install -y git python3 python3-pip python3-venv
```

### 3. Download the application

```bash
git clone https://github.com/Umair1012/Class5-DockerOptimise.git
cd Class5-DockerOptimise
```

### 4. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Your shell prompt should now begin with `(.venv)`. Always activate this
environment before installing packages or running the application.

### 5. Install Flask and the database dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

To install Flask separately, run `pip install Flask`, although the requirements
file above installs it along with the MySQL connector.

### 6. Prepare MySQL

Use an existing MySQL server or install one on the EC2 instance. For example,
create the database and a restricted application user from a MySQL admin
session:

```sql
CREATE DATABASE flask_app;
CREATE USER 'flask_user'@'%' IDENTIFIED BY 'replace-with-a-strong-password';
GRANT ALL PRIVILEGES ON flask_app.* TO 'flask_user'@'%';
FLUSH PRIVILEGES;
```

For better security, replace `%` with the application's source host whenever
possible. If MySQL is on a different instance, such as RDS, allow TCP port
`3306` from the Flask EC2 security group in the database security group. Do not
open MySQL port `3306` to the public internet.

### 7. Configure database credentials

```bash
cp .env.example .env
nano .env
```

Set `MYSQL_HOST` to `localhost` for a database on the same instance or to the
RDS endpoint when using RDS. Set the remaining values to match the database:

```dotenv
MYSQL_HOST=your-mysql-host
MYSQL_PORT=3306
MYSQL_USER=flask_user
MYSQL_PASSWORD=replace-with-a-strong-password
MYSQL_DATABASE=flask_app
```

The `.env` file is ignored by Git and must not be committed.

### 8. Start the application

```bash
source .venv/bin/activate
python app.py
```

The development server listens on all network interfaces at port `5000`. Keep
the terminal open while testing, then visit:

```text
http://YOUR_EC2_PUBLIC_IP:5000/
http://YOUR_EC2_PUBLIC_IP:5000/db-check
```

For a temporary background test process, you can use:

```bash
nohup python app.py > app.log 2>&1 &
```

Check it with `tail -f app.log` and stop it with `kill PID`, where `PID` is the
process ID printed after starting it. Flask's built-in server is suitable for
development and learning. A production deployment should use a WSGI server and
an HTTPS reverse proxy.

## Run with Docker

These steps run MySQL and the Flask application as separate containers. They
share a Docker network, while a named volume keeps the MySQL data after the
container is stopped or removed.

### 1. Configure the application

Create `.env` from the example:

```bash
cp .env.example .env
```

Set a password and database name in `.env`:

```dotenv
MYSQL_HOST=mysql
MYSQL_PORT=3306
MYSQL_USER=flask_user
MYSQL_PASSWORD=change-this-password
MYSQL_DATABASE=flask_app
```

Use `mysql` as `MYSQL_HOST` because Docker DNS resolves the MySQL container by
its container name on the shared network. Do not use `localhost`; inside the
Flask container, `localhost` refers to the Flask container itself.

### 2. Create the network and persistent volume

```bash
docker network create flask-network
docker volume create flask-mysql-data
```

### 3. Build and start the MySQL container

Run MySQL with the named volume and Docker network attached:

```bash
docker run --detach \
  --name mysql \
  --network flask-network \
  --volume flask-mysql-data:/var/lib/mysql \
  --env MYSQL_ROOT_PASSWORD=change-this-root-password \
  --env MYSQL_DATABASE=flask_app \
  --env MYSQL_USER=flask_user \
  --env MYSQL_PASSWORD=change-this-password \
  mysql:8.4
```

The database name, application user, and application password above must match
the values in `.env`. Wait until MySQL is ready before starting the application:

```bash
docker logs --follow mysql
```

MySQL is ready when the log reports that it is accepting connections. Press
`Ctrl+C` after it is ready; the container continues running.

### 4. Build and start the application container

```bash
docker build -t flask-mysql-app .
docker run --detach \
  --name flask-app \
  --network flask-network \
  --env-file .env \
  --env MYSQL_HOST=mysql \
  --publish 5000:5000 \
  flask-mysql-app
```

The application is then available at:

```bash
curl http://localhost:5000/
curl http://localhost:5000/db-check
```

The second command should return:

```json
{"message":"Connected to MySQL","status":"ok"}
```

### 5. Inspect the attached network and volume

```bash
docker ps
docker network inspect flask-network
docker volume inspect flask-mysql-data
```

To attach an existing container to the network later:

```bash
docker network connect flask-network CONTAINER_NAME
```

A named volume must be mounted when a container is created. For example:

```bash
docker run --volume flask-mysql-data:/var/lib/mysql IMAGE_NAME
```

### 6. View logs and clean up

```bash
docker logs flask-app
docker logs mysql
```

Stop and remove the containers while preserving the database:

```bash
docker stop flask-app mysql
docker rm flask-app mysql
```

Restarting MySQL with the same `flask-mysql-data` volume restores the saved
data. To also remove the network and database data, first stop and remove the
containers, then run:

```bash
docker network rm flask-network
docker volume rm flask-mysql-data
```

Removing the volume permanently deletes the stored database data.
