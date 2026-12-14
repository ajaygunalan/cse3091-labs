# Recipe for the booking-app image
# start from Python 3.12 on Debian 12 "bookworm" (its TLS gets through the campus firewall to pypi.org)
FROM python:3.12-slim-bookworm
# the libraries the app needs: installed once, inside the image
RUN pip install --no-cache-dir --retries 10 --timeout 30 fastapi uvicorn "psycopg[binary]"
WORKDIR /app
COPY app.py .
# what runs when a container starts from this image
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
