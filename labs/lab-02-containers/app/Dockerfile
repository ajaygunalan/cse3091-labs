# Recipe for the booking-app image
FROM python:3.12-slim
# the libraries the app needs: installed once, inside the image
RUN pip install --no-cache-dir fastapi uvicorn "psycopg[binary]"
WORKDIR /app
COPY app.py .
# what runs when a container starts from this image
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
