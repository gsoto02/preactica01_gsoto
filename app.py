from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp as youtube_dl
import os
import uuid
import re
import shutil
from datetime import datetime, timedelta
import threading
import time

app = Flask(__name__)

# Configuración
DOWNLOAD_FOLDER = 'downloads'
MAX_FILE_AGE_HOURS = 1
CLEANUP_INTERVAL_SECONDS = 1800  # 30 minutos

# Crear directorio de descargas
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def limpiar_archivos_viejos():
    """Limpia archivos de descarga más antiguos que MAX_FILE_AGE_HOURS"""
    try:
        ahora = datetime.now().timestamp()
        for archivo in os.listdir(DOWNLOAD_FOLDER):
            ruta = os.path.join(DOWNLOAD_FOLDER, archivo)
            if os.path.isfile(ruta):
                tiempo_archivo = os.path.getmtime(ruta)
                if ahora - tiempo_archivo > (MAX_FILE_AGE_HOURS * 3600):
                    os.remove(ruta)
                    print(f"Archivo eliminado: {archivo}")
    except Exception as e:
        print(f"Error en limpieza: {e}")

def limpieza_programada():
    """Ejecuta limpieza periódica en segundo plano"""
    while True:
        time.sleep(CLEANUP_INTERVAL_SECONDS)
        limpiar_archivos_viejos()

# Iniciar hilo de limpieza
hilo_limpieza = threading.Thread(target=limpieza_programada, daemon=True)
hilo_limpieza.start()

@app.route('/')
def index():
    limpiar_archivos_viejos()
    return render_template('index.html')

@app.route('/descargar', methods=['POST'])
def descargar_video():
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL no proporcionada'}), 400
        
        # Validar URL de TikTok
        if not re.search(r'tiktok\.com/(@\w+/video/\d+|@\w+/\d+|\w+/\d+|\w+\.\w+)', url):
            return jsonify({'error': 'URL de TikTok inválida'}), 400
        
        # Generar nombre único
        nombre_base = f"tiktok_{uuid.uuid4().hex[:8]}"
        
        # Configurar opciones de yt-dlp
        ydl_opts = {
            'outtmpl': f'{DOWNLOAD_FOLDER}/{nombre_base}.%(ext)s',
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'format': 'best',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        with youtube_dl.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            
            titulo = info.get('title', 'video_tiktok')[:50]
            duracion = info.get('duration', 0)
            
            # Buscar archivo descargado
            archivo_descargado = None
            for archivo in os.listdir(DOWNLOAD_FOLDER):
                if archivo.startswith(nombre_base):
                    archivo_descargado = archivo
                    break
            
            if archivo_descargado:
                return jsonify({
                    'success': True,
                    'titulo': titulo,
                    'duracion': duracion,
                    'archivo': archivo_descargado,
                    'mensaje': '✅ Video descargado exitosamente'
                })
            else:
                return jsonify({'error': 'Error al procesar la descarga'}), 500
                
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Servir archivo para descarga"""
    try:
        # Validar seguridad del filename
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({'error': 'Nombre de archivo inválido'}), 400
            
        ruta = os.path.join(DOWNLOAD_FOLDER, filename)
        if os.path.exists(ruta):
            return send_file(
                ruta, 
                as_attachment=True,
                download_name=filename,
                mimetype='video/mp4'
            )
        else:
            return jsonify({'error': 'Archivo no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)