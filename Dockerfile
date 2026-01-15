FROM python:3.12-slim

RUN apt-get update && apt-get install -y \
    build-essential \
    libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/*


WORKDIR /app


COPY requirements.txt /app/

RUN pip install --no-cache-dir -r requirements.txt


COPY . /app/

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN python manage.py migrate

CMD ["gunicorn", "api.wsgi:application", "--bind", "0.0.0.0:8080"]
