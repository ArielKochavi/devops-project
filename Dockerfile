FROM python:3.14-slim

WORKDIR /app

COPY ./requirements.txt .

ENV PIP_DISABLE_PIP_VERSION_CHECK=1


RUN pip install --no-cache-dir --root-user-action=ignore -r requirements.txt

COPY . .

RUN useradd --create-home appuser
USER appuser


CMD ["python" , "app.py"]