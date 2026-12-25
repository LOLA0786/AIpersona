FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p data/personas data/memory data/markets results reports audit vaults vault_audit
RUN chmod +x scripts/*.py tests/*.py setup.sh
CMD ["python", "tests/quick_test.py"]
