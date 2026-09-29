FROM python:latest

RUN apt-get update && apt-get install -y curl

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app/ /app
WORKDIR /app
CMD ["python", "main.py"]
