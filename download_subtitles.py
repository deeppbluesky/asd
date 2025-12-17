#!/usr/bin/env python3
"""
Script para descargar subtítulos de videos de YouTube
"""

import argparse
import json
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter, SRTFormatter, WebVTTFormatter
import re


def extract_video_id(url):
    """
    Extrae el ID del video de una URL de YouTube
    """
    # Patrón para diferentes tipos de URLs de YouTube
    patterns = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_available_languages(video_id):
    """
    Obtiene los idiomas disponibles para un video
    """
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        languages = []
        for transcript in transcript_list:
            languages.append({
                'code': transcript.language_code,
                'language': transcript.language,
                'is_generated': transcript.is_generated  # True si es generado automáticamente
            })
        return languages
    except Exception as e:
        print(f"Error al obtener idiomas disponibles: {str(e)}")
        return []


def download_subtitles(video_id, lang='en', format_type='srt', filename=None):
    """
    Descarga subtítulos para un video específico
    
    Args:
        video_id: ID del video de YouTube
        lang: Idioma de los subtítulos (por defecto 'en')
        format_type: Formato de salida ('srt', 'vtt', o 'text')
        filename: Nombre del archivo de salida (opcional)
    """
    try:
        # Obtener la transcripción
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=[lang])
        
        # Seleccionar formateador según tipo
        if format_type.lower() == 'srt':
            formatter = SRTFormatter()
            extension = '.srt'
        elif format_type.lower() == 'vtt':
            formatter = WebVTTFormatter()
            extension = '.vtt'
        elif format_type.lower() == 'text':
            formatter = TextFormatter()
            extension = '.txt'
        else:
            raise ValueError("Formato no soportado. Usa 'srt', 'vtt', o 'text'")
        
        # Formatear subtítulos
        formatted_subtitles = formatter.format_transcript(transcript)
        
        # Determinar nombre del archivo
        if not filename:
            filename = f"subtitles_{video_id}_{lang}{extension}"
        else:
            if not filename.endswith(extension):
                filename += extension
        
        # Guardar subtítulos en archivo
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(formatted_subtitles)
        
        print(f"Subtítulos guardados en: {filename}")
        return filename
        
    except Exception as e:
        print(f"Error al descargar subtítulos: {str(e)}")
        return None


def main():
    parser = argparse.ArgumentParser(description='Descargar subtítulos de videos de YouTube')
    parser.add_argument('url', help='URL del video de YouTube')
    parser.add_argument('-l', '--lang', default='en', help='Idioma de los subtítulos (por defecto: en)')
    parser.add_argument('-f', '--format', choices=['srt', 'vtt', 'text'], default='srt',
                        help='Formato de salida (por defecto: srt)')
    parser.add_argument('-o', '--output', help='Nombre del archivo de salida (opcional)')
    parser.add_argument('--list-languages', action='store_true',
                        help='Listar idiomas disponibles para el video')
    
    args = parser.parse_args()
    
    # Extraer ID del video
    video_id = extract_video_id(args.url)
    if not video_id:
        print("Error: No se pudo extraer el ID del video de la URL proporcionada.")
        return
    
    print(f"ID del video: {video_id}")
    
    # Si se solicita listar idiomas
    if args.list_languages:
        languages = get_available_languages(video_id)
        if languages:
            print("\nIdiomas disponibles:")
            for lang_info in languages:
                generated_text = " (generado automáticamente)" if lang_info['is_generated'] else ""
                print(f"  - {lang_info['code']}: {lang_info['language']}{generated_text}")
        else:
            print("No se encontraron subtítulos disponibles para este video.")
        return
    
    # Descargar subtítulos
    filename = download_subtitles(video_id, args.lang, args.format, args.output)
    if filename:
        print(f"¡Descarga completada! Subtítulos guardados en: {filename}")
    else:
        print("No se pudieron descargar los subtítulos.")


if __name__ == "__main__":
    main()