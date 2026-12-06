# Chai & Co shop: one small Python web app in one container image.
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE 8000
# One worker on purpose: Lab 4 scales by adding copies, not threads.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
