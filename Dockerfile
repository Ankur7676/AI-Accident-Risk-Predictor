FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir --default-timeout=180 -r requirements.txt

COPY . .

# Tell Streamlit that it's running inside Docker
ENV AM_I_IN_A_DOCKER_CONTAINER=YES

EXPOSE 8501

CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
