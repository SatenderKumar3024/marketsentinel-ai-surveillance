FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY marketsentinel marketsentinel
COPY frontend frontend
RUN python -m marketsentinel build --out /app/site
RUN useradd --create-home lab
USER lab
EXPOSE 8000
CMD ["python","-m","http.server","8000","--bind","0.0.0.0","--directory","/app/site"]
