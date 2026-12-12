# Recipe for building the "box" (container image) of the glossary API.

# 1. Start from a small, ready-made box that already has Python inside.
FROM python:3.12-slim

# 2. Work inside a folder called /code in the box.
WORKDIR /code

# 3. Copy the shopping list first and install the libraries.
#    (Docker remembers this step, so rebuilding is fast if the list doesn't change.)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy our own code into the box.
COPY app ./app
COPY tests ./tests
COPY pytest.ini .

# 5. Your name appears in every log line and in /health.
ENV STUDENT_NAME="Lilian Alsrayri"

# 6. The app listens on port 8000.
EXPOSE 8000

# 7. The command that starts the app when the box is opened.
#    0.0.0.0 means "accept visitors from outside the box".
#    --no-access-log: our own JSON logs already record every request.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
