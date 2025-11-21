# Use the official lightweight Python image
FROM python:3.13.5

# Set working directory inside the container
WORKDIR /main

# Copy all project files
COPY . .

# Install required Python packages
RUN pip install --no-cache-dir fastapi uvicorn jinja2 requests beautifulsoup4

# Expose FastAPI default port
EXPOSE 8000

# Run the FastAPI app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
