FROM python:3.12-slim
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
COPY api.py model.cbm ./
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]