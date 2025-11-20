# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application's code into the container.
# This is useful for production, but in the lab, the volume mount will override this.
COPY . .

# Default command to keep the container running if needed,
# but we'll primarily use `docker-compose run`.
CMD ["/bin/bash"]
