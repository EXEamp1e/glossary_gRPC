FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p src/generated data

RUN python generate_proto.py

EXPOSE 50051

CMD ["python", "run.py"]