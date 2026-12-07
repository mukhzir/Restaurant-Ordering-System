FROM python:3.12-slim
WORKDIR /restaurant
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY tests/ tests/
CMD ["python", "src/app.py"]
