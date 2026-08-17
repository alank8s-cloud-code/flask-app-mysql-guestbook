# Flask + MySQL Docker Setup

## 1. Environment Variables

Create a `.env` file:

```env
MYSQL_ROOT_PASSWORD=root@123

MYSQL_HOST=database
MYSQL_USER=suraj
MYSQL_PASSWORD=suraj@123
MYSQL_DATABASE=suraj_db
```

> ⚠️ Do not commit `.env` to GitHub. Add `.env` to `.gitignore`.

---

# 2. Docker Network

Create a custom Docker network:

```bash
docker network create guest-network
```

Check the network:

```bash
docker network ls
```

Inspect it:

```bash
docker network inspect guest-network
```

---

# 3. MySQL Named Volume

Create a named volume:

```bash
docker volume create mysql-data
```

Check volumes:

```bash
docker volume ls
```

Inspect the volume:

```bash
docker volume inspect mysql-data
```

---

# 4. MySQL Initialization SQL

Create:

```text
init.sql
```

Example:

```sql
CREATE DATABASE IF NOT EXISTS suraj_db;

USE suraj_db;

CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO messages (name, message)
VALUES
('Suraj', 'Welcome to my Flask + MySQL Docker application!'),
('DevOps', 'This application is running using Docker.');
```

Mount it into MySQL:

```bash
-v ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro
```

### What does `:ro` mean?

`ro` = **read-only**

The container can read `init.sql`, but cannot modify the file on your host.

---

# 5. MySQL Container

Run MySQL:

```bash
docker run -d \
  --name database \
  --network guest-network \
  -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD='root@123' \
  -e MYSQL_USER='suraj' \
  -e MYSQL_PASSWORD='suraj@123' \
  -e MYSQL_DATABASE='suraj_db' \
  -v mysql-data:/var/lib/mysql \
  -v ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro \
  mysql:8.0
```

Check:

```bash
docker ps
```

Check MySQL logs:

```bash
docker logs database
```

Follow logs live:

```bash
docker logs -f database
```

---

# 6. Test MySQL Container

Enter the MySQL container:

```bash
docker exec -it database bash
```

Then:

```bash
mysql -u suraj -p
```

Enter:

```text
suraj@123
```

Check databases:

```sql
SHOW DATABASES;
```

Use the database:

```sql
USE suraj_db;
```

Check tables:

```sql
SHOW TABLES;
```

Check data:

```sql
SELECT * FROM messages;
```

Exit MySQL:

```sql
exit;
```

Exit container:

```bash
exit
```

---

# 7. Flask Docker Image

Build the Flask image:

```bash
docker build -t guestbook:flask_mysql .
```

Check the image:

```bash
docker images
```

Or:

```bash
docker images | grep guestbook
```

---

# 8. Backend Container

Run the Flask backend:

```bash
docker run -d \
  --name backend-app \
  --network guest-network \
  -p 5000:5000 \
  -e MYSQL_HOST=database \
  -e MYSQL_USER=suraj \
  -e MYSQL_PASSWORD='suraj@123' \
  -e MYSQL_DATABASE=suraj_db \
  guestbook:flask_mysql
```

Check:

```bash
docker ps
```

Application:

```text
http://localhost:5000
```

---

# 9. Important Docker Networking Concept

The containers are:

```text
                    guest-network
                         │
             ┌───────────┴───────────┐
             │                       │
      backend-app                 database
       Flask                    MySQL 8.0
       :5000                     :3306
```

Inside the backend container:

```env
MYSQL_HOST=database
```

Do **NOT** use:

```env
MYSQL_HOST=localhost
```

because `localhost` inside `backend-app` means:

```text
backend-app itself
```

Docker DNS resolves:

```text
database
   ↓
MySQL container IP
```

Therefore:

```python
MYSQL_HOST = os.getenv("MYSQL_HOST", "database")
```

works.

---

# 10. Create Python Virtual Environment

The virtual environment is for **local development**.

Create it:

```bash
python3 -m venv flask-venv
```

Activate it:

```bash
source flask-venv/bin/activate
```

You should see:

```text
(flask-venv)
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Check installed packages:

```bash
pip list
```

Run Flask locally:

```bash
python app.py
```

Deactivate:

```bash
deactivate
```

### Important

Do NOT commit `flask-venv` to Git.

Your `.gitignore` should contain:

```gitignore
flask-venv/
venv/
.venv/
__pycache__/
*.pyc
.env
```

The virtual environment is only for local development.

Docker creates its own Python environment inside the image.

---

# 11. Docker Debugging Commands

## Check running containers

```bash
docker ps
```

All containers:

```bash
docker ps -a
```

---

## Check container logs

Backend:

```bash
docker logs backend-app
```

Follow logs:

```bash
docker logs -f backend-app
```

MySQL:

```bash
docker logs database
```

---

## Enter a running container

Backend:

```bash
docker exec -it backend-app bash
```

If `bash` doesn't exist:

```bash
docker exec -it backend-app sh
```

MySQL:

```bash
docker exec -it database bash
```

---

## Check environment variables

Backend:

```bash
docker exec backend-app env | grep MYSQL
```

You should see:

```text
MYSQL_HOST=database
MYSQL_USER=suraj
MYSQL_PASSWORD=suraj@123
MYSQL_DATABASE=suraj_db
```

---

## Check container IP

```bash
docker inspect database
```

A shorter command:

```bash
docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' database
```

Backend:

```bash
docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' backend-app
```

---

# 12. Check Docker Network

```bash
docker network inspect guest-network
```

Look for:

```text
Containers
```

You should find:

```text
database
backend-app
```

This confirms both containers are connected to the same network.

---

# 13. Test Backend → MySQL Connectivity

Enter the backend:

```bash
docker exec -it backend-app bash
```

Try resolving the MySQL container:

```bash
getent hosts database
```

If available, test port 3306:

```bash
nc -zv database 3306
```

Expected result:

```text
database (...) 3306 open
```

If `nc` isn't installed, you can use Python:

```bash
python -c "import socket; print(socket.create_connection(('database', 3306), 5))"
```

This is a very useful Docker networking test.

---

# 14. Check Port Mapping

```bash
docker port database
```

Expected:

```text
3306/tcp -> 0.0.0.0:3306
```

Backend:

```bash
docker port backend-app
```

Expected:

```text
5000/tcp -> 0.0.0.0:5000
```

---

# 15. Inspect Container Configuration

```bash
docker inspect backend-app
```

Useful filtered commands:

```bash
docker inspect backend-app | grep -i network
```

```bash
docker inspect backend-app | grep -i MYSQL
```

```bash
docker inspect database | grep -i Mounts
```

---

# 16. Check Docker Volume

List volumes:

```bash
docker volume ls
```

Inspect:

```bash
docker volume inspect mysql-data
```

Check which container is using it:

```bash
docker inspect database
```

Look under:

```text
Mounts
```

You should see:

```text
Source: mysql-data
Destination: /var/lib/mysql
```

---

# 17. Check Container Processes

```bash
docker top database
```

```bash
docker top backend-app
```

---

# 18. Check Resource Usage

```bash
docker stats
```

Specific containers:

```bash
docker stats database backend-app
```

This shows:

```text
CPU
Memory
Network I/O
Block I/O
PIDs
```

---

# 19. Restart Containers

```bash
docker restart database
```

```bash
docker restart backend-app
```

Check:

```bash
docker ps
```

---

# 20. Stop and Start

Stop:

```bash
docker stop backend-app database
```

Start:

```bash
docker start database backend-app
```

---

# 21. Remove Containers

```bash
docker rm backend-app
```

```bash
docker rm database
```

If running:

```bash
docker rm -f backend-app database
```

> Removing the MySQL container does NOT remove the named volume `mysql-data`.

Your database data remains in the volume.

---

# 22. Important MySQL Initialization Behavior

This command:

```bash
-v ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro
```

does **not** mean MySQL runs `init.sql every time the container starts`.

MySQL initialization scripts are normally executed when the database data directory is initialized for the first time.

Because you have:

```bash
-v mysql-data:/var/lib/mysql
```

the database survives container deletion/recreation.

Therefore, if you change `init.sql` and want MySQL to initialize from scratch:

```bash
docker rm -f database
```

Then remove the volume:

```bash
docker volume rm mysql-data
```

Then recreate the volume/container:

```bash
docker volume create mysql-data
```

and run the MySQL container again.

⚠️ **Removing `mysql-data` deletes your stored MySQL data.**

---

# 23. Complete Architecture

```text
                         Host Machine
                              │
              ┌───────────────┴────────────────┐
              │                                │
          Port 5000                        Port 3306
              │                                │
              ▼                                ▼
      ┌───────────────┐              ┌────────────────┐
      │  backend-app  │              │    database    │
      │               │              │                │
      │ Flask/Python  │─────────────▶│    MySQL 8.0   │
      │               │ guest-network│                │
      └───────────────┘              └───────┬────────┘
                                             │
                                             ▼
                                      mysql-data volume
```

The important flow is:

```text
Browser
   ↓
localhost:5000
   ↓
backend-app
   ↓
guest-network
   ↓
database:3306
   ↓
MySQL
   ↓
mysql-data
```

---

# 24. Useful Debugging Order

When the Flask application cannot connect to MySQL, debug in this order:

```bash
docker ps
```

↓

```bash
docker logs backend-app
```

↓

```bash
docker logs database
```

↓

```bash
docker exec backend-app env | grep MYSQL
```

↓

```bash
docker network inspect guest-network
```

↓

```bash
docker exec backend-app getent hosts database
```

↓

```bash
docker exec backend-app python -c "import socket; print(socket.create_connection(('database', 3306), 5))"
```

↓

Enter MySQL:

```bash
docker exec -it database mysql -u suraj -p
```

Then:

```sql
SHOW DATABASES;
USE suraj_db;
SHOW TABLES;
SELECT * FROM messages;
```

This gives you a systematic way to find whether the problem is:

**Container → Environment → Network → Port → MySQL → Database → Table → Application**
