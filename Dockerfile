# -----------------------------------------------------------------------------
# Dockerfile - FALTABA COMPLETAMENTE
# -----------------------------------------------------------------------------
dockerfile_content = """
# Dockerfile
FROM python:3.11-slim

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .

# Instalar dependencias Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código fuente
COPY . .

# Crear directorio para datos
RUN mkdir -p data/stocks

# Configurar variables de entorno
ENV PYTHONPATH=/app
ENV FLASK_ENV=production

# Exponer puerto
EXPOSE 5000

# Comando por defecto
CMD ["python", "run.py"]