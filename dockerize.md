# 🐳 GuestBook — Flask + MySQL Dockerized Application

A simple **two-tier web application** where users can:

* Add their name and message
* View all messages
* Delete messages
* Check application/database health

The application is built using:

* 🐍 Python
* 🌐 Flask
* 🗄️ MySQL
* 🐳 Docker
* 🎨 HTML/CSS

The application was originally designed to run directly on the host machine. It has now been **Dockerized** so the Flask application can run inside a Docker container while connecting to MySQL through the Docker network.

---

# 📌 Architecture

```text
                    Browser
                       |
                       | HTTP :5000
                       v
              ┌──────────────────┐
              │   Flask App      │
              │   Container      │
              │                  │
              │   Python + Flask │
              └────────┬─────────┘
                       |
                       | MySQL :3306
                       |
                Docker Network
                       |
                       v
              ┌──────────────────┐
              │   MySQL          │
              │   Container      │
              │                  │
              │   messages_db    │
              └──────────────────┘
```

### Request Flow

```text
User
  |
  | http://localhost:5000
  v
Flask Container
  |
  | MYSQL_HOST=mysql
  | MYSQL_PORT=3306
  v
MySQL Container
  |
  v
messages_db
  |
  v
messages table
```

---

# 🧠 What Did We Dockerize?

Before Docker:

```text
Host Machine
│
├── Python
├── Flask
├── MySQL
└── Application
```

After Docker:

```text
Host Machine
│
└── Docker
    │
    ├── Flask Container
    │   ├── Python
    │   ├── Flask
    │   └── Application
    │
    └── MySQL Container
        └── MySQL
```

Docker packages the Flask application's runtime environment into a container so the application does not depend on Python/Flask being installed directly on the host.

---

# 📁 Project Structure

```text
flask-app-dockerize/
│
├── app.py
├── Dockerfile
├── .dockerignore
├── .env.example
├── .gitignore
├── requirements.txt
├── init.sql
├── message.sql
├── command-for-project.md
├── README.md
│
└── templates/
    └── index.html
```

### Important Files

| File                   | Purpose                                      |
| ---------------------- | -------------------------------------------- |
| `app.py`               | Flask application                            |
| `Dockerfile`           | Instructions to build the Flask Docker image |
| `requirements.txt`     | Python dependencies                          |
| `.dockerignore`        | Files excluded from Docker build context     |
| `.env.example`         | Example environment variables                |
| `init.sql`             | MySQL database initialization                |
| `message.sql`          | Database/table/sample data SQL               |
| `templates/index.html` | Web interface                                |

---

# 🐳 Dockerfile

The current Dockerfile uses the official Python 3.12 slim image, installs the Python dependencies, copies the application into the image, exposes port `5000`, and starts Flask with `app.py`.

```dockerfile
# Base image
FROM python:3.12-slim

# Set the working directory
WORKDIR /app

# Copy dependency file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Document the application port
EXPOSE 5000

# Start Flask application
CMD ["python", "app.py"]
```

---

# 🔍 Understanding the Dockerfile

## 1. `FROM`

```dockerfile
FROM python:3.12-slim
```

### What?

Defines the base image for the Docker image.

### Why?

The Flask application requires Python.

Instead of installing Python manually inside the container, we start from an image that already contains Python.

### How?

Docker pulls:

```text
python:3.12-slim
```

and uses it as the starting point.

---

## 2. `WORKDIR`

```dockerfile
WORKDIR /app
```

### What?

Sets `/app` as the working directory inside the container.

### Why?

It keeps application files organized.

Instead of working in `/`, our application runs from:

```text
/app
```

---

## 3. Copy dependencies

```dockerfile
COPY requirements.txt .
```

### What?

Copies `requirements.txt` from the host into `/app`.

### Why?

We need the Python dependencies before running Flask.

---

## 4. Install dependencies

```dockerfile
RUN pip install --no-cache-dir -r requirements.txt
```

### What?

Installs the Python packages required by the application.

For example:

```text
Flask
mysql-connector-python
python-dotenv
```

### Why `--no-cache-dir`?

It prevents pip from keeping its package cache inside the image.

This helps keep the final image smaller.

---

## 5. Copy application

```dockerfile
COPY . .
```

### What?

Copies the application source code into the image.

For example:

```text
app.py
templates/
```

---

## 6. EXPOSE

```dockerfile
EXPOSE 5000
```

### What?

Documents that the application listens on port `5000`.

### Important

`EXPOSE` **does not publish the port to the host**.

We still need:

```bash
-p 5000:5000
```

when running the container.

---

## 7. CMD

```dockerfile
CMD ["python", "app.py"]
```

### What?

Defines the default command executed when the container starts.

### Flow

```text
docker run
   |
   v
python app.py
   |
   v
Flask starts
   |
   v
0.0.0.0:5000
```

---

# 🚫 .dockerignore

The repository contains a `.dockerignore` file that excludes files such as the local virtual environment, Markdown files, and `message.sql` from the Docker build context.

Current concept:

```text
flask-venv
*.md
message.sql
```

### Why use `.dockerignore`?

Without `.dockerignore`, Docker sends unnecessary files to the Docker daemon/build system.

For example:

```text
flask-venv/
```

can contain many files that are not required inside the image.

---

# 🔐 Environment Variables

The Flask application reads MySQL configuration using environment variables:

```python
MYSQL_HOST = os.getenv("MYSQL_HOST", "mysql")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "rootpassword")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "messages_db")
```

These defaults are visible in the current `app.py`.

| Variable         | Purpose                       |
| ---------------- | ----------------------------- |
| `MYSQL_HOST`     | MySQL hostname/container name |
| `MYSQL_USER`     | MySQL username                |
| `MYSQL_PASSWORD` | MySQL password                |
| `MYSQL_DATABASE` | Database name                 |

### Docker Example

```text
MYSQL_HOST=mysql
MYSQL_USER=root
MYSQL_PASSWORD=rootpassword
MYSQL_DATABASE=messages_db
```

The important difference is:

```text
Local machine:
MYSQL_HOST=localhost

Docker network:
MYSQL_HOST=mysql
```

`mysql` represents the MySQL container/service name on the Docker network.

---

# 🐳 Build the Docker Image

## Step 1 — Clone the repository

```bash
git clone https://github.com/alank8s-cloud-code/flask-app-dockerize.git
```

```bash
cd flask-app-dockerize
```

---

## Step 2 — Build the image

```bash
docker build -t flask-app .
```

### What happens?

```text
Dockerfile
    |
    v
docker build
    |
    v
Base Python Image
    |
    v
Install Dependencies
    |
    v
Copy Application
    |
    v
Docker Image
```

Check the image:

```bash
docker images
```

You should see:

```text
flask-app
```

---

# ▶️ Run the Flask Container

```bash
docker run -d \
  --name flask-app \
  -p 5000:5000 \
  flask-app
```

Check the container:

```bash
docker ps
```

---

# 🌐 Access the Application

Open:

```text
http://localhost:5000
```

The Flask application runs on port `5000`.

The application itself is configured to listen on:

```python
host="0.0.0.0"
port=5000
```

This is important inside Docker because the Flask server must listen on the container's network interface rather than only `localhost`.

---

# 🗄️ Flask + MySQL Communication

The Flask application needs MySQL.

The important configuration is:

```text
MYSQL_HOST=mysql
```

Why?

Because containers communicate using the Docker network.

For example:

```text
flask-app
    |
    | mysql:3306
    v
mysql
```

The Flask container should **not** use:

```text
localhost
```

for MySQL when MySQL is running in another container.

Inside the Flask container:

```text
localhost
```

means:

```text
Flask container itself
```

while:

```text
mysql
```

means:

```text
MySQL container
```

---

# 🔗 Docker Network

Create a Docker network:

```bash
docker network create guest-network
```

Run MySQL on the network:

```bash
docker run -d \
  --name mysql \
  --network guest-network \
  -e MYSQL_ROOT_PASSWORD=rootpassword \
  -e MYSQL_DATABASE=messages_db \
  mysql:8.0
```

Run Flask on the same network:

```bash
docker run -d \
  --name flask-app \
  --network guest-network \
  -p 5000:5000 \
  -e MYSQL_HOST=mysql \
  -e MYSQL_USER=root \
  -e MYSQL_PASSWORD=rootpassword \
  -e MYSQL_DATABASE=messages_db \
  flask-app
```

Now:

```text
Browser
   |
   | localhost:5000
   v
Flask Container
   |
   | mysql:3306
   v
MySQL Container
```

---

# 🔎 Check Running Containers

```bash
docker ps
```

Example:

```text
CONTAINER ID   IMAGE        PORTS
xxxxx          flask-app    0.0.0.0:5000->5000/tcp
xxxxx          mysql:8.0   3306/tcp
```

---

# 📜 View Flask Logs

```bash
docker logs flask-app
```

Follow logs continuously:

```bash
docker logs -f flask-app
```

Stop following:

```text
Ctrl + C
```

---

# 🖥️ Enter the Flask Container

```bash
docker exec -it flask-app /bin/bash
```

If Bash is unavailable:

```bash
docker exec -it flask-app /bin/sh
```

Check the application:

```bash
ls
```

Expected:

```text
Dockerfile
app.py
requirements.txt
templates
```

---

# 🔐 Check Environment Variables

```bash
docker exec flask-app env | grep MYSQL
```

Example:

```text
MYSQL_HOST=mysql
MYSQL_USER=root
MYSQL_PASSWORD=rootpassword
MYSQL_DATABASE=messages_db
```

---

# ❤️ Health Check

The application provides:

```text
/health
```

Test it:

```bash
curl http://localhost:5000/health
```

Expected response:

```json
{
  "status": "healthy",
  "database": "connected"
}
```

The `/health` endpoint actually attempts a MySQL connection and executes `SELECT 1`, so it checks more than just whether Flask is running.

---

# 🛑 Stop the Application

```bash
docker stop flask-app
```

---

# 🗑️ Remove the Container

```bash
docker rm flask-app
```

---

# 🗑️ Remove the Image

```bash
docker rmi flask-app
```

---

# 🔄 Rebuild After Code Changes

If you modify the application:

```bash
docker build -t flask-app .
```

Then recreate the container:

```bash
docker stop flask-app
docker rm flask-app
```

```bash
docker run -d \
  --name flask-app \
  --network guest-network \
  -p 5000:5000 \
  -e MYSQL_HOST=mysql \
  -e MYSQL_USER=root \
  -e MYSQL_PASSWORD=rootpassword \
  -e MYSQL_DATABASE=messages_db \
  flask-app
```

---

# 🧪 Useful Docker Commands

### List images

```bash
docker images
```

### List running containers

```bash
docker ps
```

### List all containers

```bash
docker ps -a
```

### View logs

```bash
docker logs flask-app
```

### Follow logs

```bash
docker logs -f flask-app
```

### Inspect container

```bash
docker inspect flask-app
```

### Inspect network

```bash
docker network inspect guest-network
```

### Execute command inside container

```bash
docker exec -it flask-app /bin/bash
```

### Stop container

```bash
docker stop flask-app
```

### Start stopped container

```bash
docker start flask-app
```

### Remove container

```bash
docker rm flask-app
```

---

# ⚠️ Common Problems

## 1. Flask container cannot connect to MySQL

### Problem

You may see:

```text
Could not connect to MySQL
```

### Check

```bash
docker logs flask-app
```

Verify:

```bash
docker exec flask-app env | grep MYSQL
```

Make sure:

```text
MYSQL_HOST=mysql
```

and both containers are on the same network.

---

# 2. Using `localhost` for MySQL

This is a common Docker mistake.

❌ Wrong:

```text
MYSQL_HOST=localhost
```

when MySQL is running in another container.

✅ Correct:

```text
MYSQL_HOST=mysql
```

---

# 3. Port already in use

If you get:

```text
Bind for 0.0.0.0:5000 failed
```

check:

```bash
sudo lsof -i :5000
```

Or use another host port:

```bash
docker run -d \
  -p 5001:5000 \
  flask-app
```

Then access:

```text
http://localhost:5001
```

The mapping means:

```text
Host       Container
5001   ->  5000
```

---

# 4. Container exits immediately

Check:

```bash
docker ps -a
```

Then:

```bash
docker logs flask-app
```

The logs usually tell you why the container stopped.

---

# 🧠 Docker Concepts Practiced

This project demonstrates the following Docker concepts:

* Dockerfile
* Docker image
* Docker container
* Base images
* `FROM`
* `WORKDIR`
* `COPY`
* `RUN`
* `EXPOSE`
* `CMD`
* Docker build context
* `.dockerignore`
* Port mapping
* Environment variables
* Container networking
* Container-to-container communication
* Docker logs
* `docker exec`
* Container lifecycle
* Flask + MySQL architecture

---

# 🎯 DevOps Learning

This project helped convert a manually configured application:

```text
Python
+
Flask
+
MySQL
```

into a containerized application:

```text
Docker
│
├── Flask Container
│
└── MySQL Container
```

The main DevOps concept is **consistent application environments**.

Instead of requiring every developer to manually install and configure the same Python and Flask environment, Docker packages the application environment into an image.

---

# 🚀 Next Step

The next improvement is to replace the multiple `docker run` commands with **Docker Compose**.

Target architecture:

```text
docker-compose.yml
        |
        +--------------------+
        |                    |
        v                    v
 Flask Service          MySQL Service
        |                    |
        +------ Network -----+
                 |
                 v
             Application
```

Docker Compose will allow the complete application stack to be started with:

```bash
docker compose up -d
```

and stopped with:

```bash
docker compose down
```

---

# 📚 What I Learned

Through this project, I learned how to:

1. Create a Dockerfile for a Flask application.
2. Build a Docker image.
3. Run a Flask application inside a container.
4. Publish a container port to the host.
5. Pass configuration using environment variables.
6. Connect Flask to MySQL using Docker networking.
7. Understand why `localhost` is different inside a container.
8. Use `.dockerignore`.
9. Inspect containers and view logs.
10. Debug container-to-container communication.

---

# 🔗 Repository

GitHub:

https://github.com/alank8s-cloud-code/flask-app-dockerize

---

# 👨‍💻 Author

**Alan**

Learning Docker, DevOps, Cloud, CI/CD, and AWS.

#90DaysOfDevOps #Docker #Flask #Python #MySQL #DevOps #Containerization
