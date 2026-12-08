FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Gradio app
COPY gradio_app/app.py .

# Expose Gradio default port
EXPOSE 7860

# Run Gradio app
CMD ["python", "app.py"]
