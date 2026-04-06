# Dockerfile básico para TikTok Downloader
# Imagen base con Python 3.11
FROM python:3.11-slim

# Etiquetas metadata
LABEL maintainer="gabriela.soto@tecsup.edu.pe"
LABEL description="Aplicación para descargar videos de TikTok sin marca de agua"
LABEL version="1.0.0"

# Variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Establecer directorio de trabajo
WORKDIR /app

# Copiar archivo de dependencias
COPY requirements.txt .

# Instalar dependencias Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código fuente
COPY . .

# Crear directorio para descargas
RUN mkdir -p downloads

# Exponer puerto
EXPOSE 5000

# Comando para ejecutar la aplicación
CMD ["python", "app.py"]