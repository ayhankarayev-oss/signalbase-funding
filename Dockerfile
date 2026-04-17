FROM python:3.10
WORKDIR /code
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt
COPY . .
# entry-point is in backend/main.py. We run from inside backend to preserve import logic relative to the app core.
WORKDIR /code/backend
# Ensure the app runs on port 7860 for Hugging Face
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
