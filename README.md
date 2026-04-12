# Spotify Playlist ETL Pipeline 🎵

Este es un proyecto personal que implementa un pipeline **ETL (Extract, Transform, Load)** para automatizar la extracción de datos de la API de Spotify, procesarlos con Python y prepararlos para análisis.

## 🛠️ Arquitectura del Pipeline
El proyecto está modularizado siguiendo las mejores prácticas de ingeniería de datos:

* **Extract:** Consumo de la API de Spotify Web (Spotipy) para obtener metadatos de canciones y playlists.
* **Transform:** Limpieza de datos, manejo de tipos y normalización de timestamps usando Pandas.
* **Load:** Carga de los datos transformados (puedes mencionar si lo mandas a un CSV, JSON o una DB).

## 🚀 Tecnologías
* **Python 3.14**
* **Pandas** (Data Wrangling)
* **Spotify API** (OAuth2 Authentication)
* **Python-dotenv** (Gestión segura de variables de entorno)
