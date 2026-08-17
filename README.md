# GuestBook — Flask + MySQL Message Board

A simple two-tier web application where visitors can:

* Add their name and message
* View all messages
* Delete messages
* Check application/database health

Built with:

* Python
* Flask
* MySQL
* HTML/CSS
* Docker

---

# Architecture

## Without Docker

```text
Browser
   |
   | HTTP :5000
   v
Flask Application
   |
   | MySQL :3306
   v
MySQL Server
installed on host machine
```

## With Docker

```text
                 Docker Host
                      |
             Docker Network
                      |
          +-----------+-----------+
          |                       |
          v                       v
   Flask Container          MySQL Container
      :5000                    :3306
          |                       |
          +-----------------------+
                MySQL connection
```

The Flask container communicates with the MySQL container using the Docker service/container name:

```text
mysql
```

---

# Project Structure

```text
flask-app-dockerize/
│
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .env.example
├── .gitignore
├── init.sql
├── message.sql
├── command-for-project.md
├── dockerize.md
├── README.md
│
└── templates/
    └── index.html
```

---

# Prerequisites

## Option 1 — Run without Docker

You need:

* Python 3.10+
* pip
* MySQL 8.0+

## Option 2 — Run with Docker

You need:

* Docker
* Docker Compose

Check Docker:

```bash
docker --version
docker compose version
```

---

# Option 1 — Run Flask + MySQL Without Docker

This method runs:

* Flask directly on your machine
* MySQL directly on your machine

## Step 1 — Clone the repository

```bash
git clone https://github.com/alank8s-cloud-code/flask-app-dockerize.git
cd flask-app-dockerize
```

## Step 2 — Start MySQL

On Ubuntu/Debian:

```bash
sudo systemctl start mysql
```

Check:

```bash
sudo systemctl status mysql
```

## Step 3 — Create the database

Run:

```bash
mysql -u root -p < message.sql
```

This creates:

```text
messages_db
```

and the:

```text
messages
```

table.

Verify:

```bash
mysql -u root -p -e "USE messages_db; SELECT * FROM messages;"
```

---

## Step 4 — Create Python virtual environment

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

On Windows:

```powershell
venv\Scripts\activate
```

---

## Step 5 — Install dependencies

```bash
pip install -r requirements.txt
```

---

## Step 6 — Configure environment variables

Copy:

```bash
cp .env.example .env
```

For a non-Docker setup, use:

```env
MYSQL_HOST=localhost
MYSQL_USER=roott
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=messages_db
```

The important difference is:

```text
Non-Docker:
MYSQL_HOST=localhost

Docker:
MYSQL_HOST=mysql
```

---

## Step 7 — Run Flask

```bash
python app.py
```

The application should be available at:

```text
http://localhost:5000
```

Open it in your browser.

---

# Option 2 — Run the Application with Docker

Docker allows us to package the Flask application into a container.

The recommended architecture is:

```text
                 Browser
                    |
                    | localhost:5000
                    v
          +-------------------+
          | Flask Container   |
          |                   |
          | Python + Flask    |
          +---------+---------+
                    |
                    | mysql:3306
                    v
          +-------------------+
          | MySQL Container   |
          |                   |
          | MySQL Database    |
          +-------------------+
```

Both containers should be connected to the same Docker network.

---

# Dockerfile

The project already contains a `Dockerfile`.

A typical Flask Dockerfile performs these steps:

```text
1. Select Python base image
2. Set working directory
3. Copy requirements.txt
4. Install Python dependencies
5. Copy application source code
6. Expose Flask port
7. Start Flask application
```

Example:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

---

# Build the Docker Image

From the project root:

```bash
docker build -t flask-app .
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

# Run Flask Container

If MySQL is running directly on your host machine, Docker networking needs special configuration.

For Linux, one simple approach is:

```bash
docker run -d \
  --name flask-app \
  -p 5000:5000 \
  --env-file .env \
  flask-app
```

However, for a complete Docker setup, it is better to run **both Flask and MySQL inside Docker** using Docker Compose.

---

# Recommended — Docker Compose

For this project, Docker Compose is the preferred approach because the application has two services:

```text
Flask
  +
MySQL
```

Create:

```text
docker-compose.yml
```

Example:

```yaml
services:

  flask-app:
    build: .
    container_name: flask-app
    ports:
      - "5000:5000"
    environment:
      MYSQL_HOST: mysql
      MYSQL_USER: root
      MYSQL_PASSWORD: rootpassword
      MYSQL_DATABASE: messages_db
    depends_on:
      - mysql

  mysql:
    image: mysql:8.0
    container_name: mysql
    environment:
      MYSQL_ROOT_PASSWORD: rootpassword
      MYSQL_DATABASE: messages_db
    volumes:
      - mysql-data:/var/lib/mysql
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro

volumes:
  mysql-data:
```

---

# Start the Application with Docker Compose

Build and start:

```bash
docker compose up --build
```

Run in detached mode:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

You should see something similar to:

```text
NAME
flask-app
mysql
```

---

# Open the Application

Open:

```text
http://localhost:5000
```

You should see the GuestBook application.

---

# Check Application Health

The application provides a health endpoint:

```bash
curl http://localhost:5000/health
```

A successful response confirms that the Flask application can communicate with MySQL.

---

# Check Docker Logs

Flask logs:

```bash
docker compose logs flask-app
```

Follow Flask logs:

```bash
docker compose logs -f flask-app
```

MySQL logs:

```bash
docker compose logs mysql
```

Follow all logs:

```bash
docker compose logs -f
```

---

# Check Containers

```bash
docker ps
```

You should see:

```text
flask-app
mysql
```

---

# Enter the Flask Container

```bash
docker exec -it flask-app /bin/bash
```

If Bash is unavailable:

```bash
docker exec -it flask-app /bin/sh
```

---

# Enter the MySQL Container

```bash
docker exec -it mysql mysql -u root -p
```

Then:

```sql
USE messages_db;

SELECT * FROM messages;
```

---

# Docker Network

Docker Compose automatically creates a network for the services.

The important concept is:

```text
Flask Container
      |
      | MYSQL_HOST=mysql
      |
      v
MySQL Container
```

Inside the Docker network, Flask does **not** use:

```env
MYSQL_HOST=localhost
```

Instead:

```env
MYSQL_HOST=mysql
```

Why?

Because `mysql` is the Docker Compose service name and Docker's internal DNS allows the Flask container to resolve that name to the MySQL container.

---

# Stop the Application

Stop containers:

```bash
docker compose stop
```

Stop and remove containers:

```bash
docker compose down
```

---

# Remove Containers and Volumes

To remove the MySQL data volume as well:

```bash
docker compose down -v
```

⚠️ Be careful with this command.

The `-v` option removes the Docker volume containing MySQL data.

---

# Rebuild the Application

If you change the Flask application or Dockerfile:

```bash
docker compose up --build
```

If you only want to rebuild:

```bash
docker compose build
```

Then:

```bash
docker compose up -d
```

---

# Useful Docker Commands

### List containers

```bash
docker ps
```

### List all containers

```bash
docker ps -a
```

### List images

```bash
docker images
```

### View Flask logs

```bash
docker logs flask-app
```

### Enter Flask container

```bash
docker exec -it flask-app /bin/bash
```

### Enter MySQL container

```bash
docker exec -it mysql mysql -u root -p
```

### Stop Compose application

```bash
docker compose down
```

### Rebuild application

```bash
docker compose up --build
```

---

# Environment Variables

The application uses environment variables for database configuration.

| Variable         | Non-Docker          | Docker                |
| ---------------- | ------------------- | --------------------- |
| `MYSQL_HOST`     | `localhost`         | `mysql`               |
| `MYSQL_USER`     | `root`              | `root`                |
| `MYSQL_PASSWORD` | Your MySQL password | Docker MySQL password |
| `MYSQL_DATABASE` | `messages_db`       | `messages_db`         |

The most important concept is:

```text
localhost
```

means the current machine/container.

While:

```text
mysql
```

means the MySQL service/container inside the Docker network.

---

# Docker Data Persistence

The MySQL service uses a named volume:

```yaml
volumes:
  - mysql-data:/var/lib/mysql
```

This means MySQL data is stored outside the container's writable layer.

Architecture:

```text
MySQL Container
      |
      | /var/lib/mysql
      v
Docker Named Volume
      |
      v
mysql-data
```

Therefore, removing the MySQL container does not automatically remove the database data.

To remove the data:

```bash
docker compose down -v
```

---

# Troubleshooting

## Flask cannot connect to MySQL

Check:

```bash
docker compose ps
```

Make sure both services are running.

Check MySQL logs:

```bash
docker compose logs mysql
```

Check Flask logs:

```bash
docker compose logs flask-app
```

For Docker, verify:

```env
MYSQL_HOST=mysql
```

For non-Docker execution:

```env
MYSQL_HOST=localhost
```

---

## Port 5000 already in use

Check:

```bash
sudo lsof -i :5000
```

Stop the process using the port, or change the host port.

For example:

```yaml
ports:
  - "5001:5000"
```

Then access:

```text
http://localhost:5001
```

The first port is the host port:

```text
5001
```

The second port is the container port:

```text
5000
```

---

# Learning Objectives

This project demonstrates:

* Flask application development
* MySQL database integration
* Environment variables
* Python virtual environments
* Dockerfile
* Docker image creation
* Docker containers
* Docker networking
* Docker Compose
* Container-to-container communication
* Docker named volumes
* Database persistence
* Port mapping
* Container logs
* Health checks
* Basic troubleshooting

---

# Docker Learning Flow

```text
Flask Application
       |
       v
Dockerfile
       |
       v
Docker Image
       |
       v
Docker Container
       |
       v
Docker Compose
       |
       +----------------+
       |                |
       v                v
 Flask Container    MySQL Container
       |                |
       +-------+--------+
               |
               v
         Docker Network
               |
               v
          MySQL Volume
```

---

# GitHub Repository

Source code:

https://github.com/alank8s-cloud-code/flask-app-dockerize

---

# Summary

This project can now be understood and run in **two different environments**:

### Without Docker

```text
Host Machine
 ├── Flask
 └── MySQL
```

Run:

```bash
python app.py
```

### With Docker

```text
Docker
 ├── Flask Container
 └── MySQL Container
```

Run:

```bash
docker compose up --build
```

For DevOps practice, the Docker Compose approach is especially useful because it demonstrates **containerization, networking, environment variables, service discovery, volumes, and multi-container application architecture**.

