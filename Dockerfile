#Base image of the project

FROM python:3.12-slim

# Set the working directory

WORKDIR /app

# Copy the Dependency

COPY requirements.txt .

# Install the dependency

RUN pip install --no-cache-dir -r requirements.txt 

# Copy the entire application into the container

COPY . .

# Expose the port

EXPOSE 5000

# Run the application

CMD ["python", "app.py"]


