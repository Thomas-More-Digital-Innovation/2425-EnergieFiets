# Basis image met Python
FROM python:3.10-slim

# Werkdirectory in container
WORKDIR /app

# Kopieer requirements file (maak die eerst aan, zie uitleg hieronder)
COPY requirements.txt .

# Installeer dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Kopieer de rest van je app code
COPY . .

# Open poort 5000
EXPOSE 5000

# Start de Flask app
CMD ["python3", "app.py"]
