FROM python:3.14-slim

WORKDIR /app


COPY requirements .

RUN pip install -r --no-cache-dir requirements.txt

COPY . .

CMD ["python" , "app.py"]