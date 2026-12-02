##BASE
FROM python:3.13-alpine

WORKDIR /app
COPY main.py .

EXPOSE 8000

CMD ["python", "main.py"]
