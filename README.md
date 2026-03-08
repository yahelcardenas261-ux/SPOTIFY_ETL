# Spotify ETL pipeline

## API

Use la spotify web api porque devuelve datos JSON sobre canciones, artistas y albumes. Aparte de esto me servira en un proyecto furuto más complejo que usara esta misma API.

## Transformaciones

1. name: todo a minusculas y sin espacios extra.
2. duration: convierto la duracion de ms a minutos.
3. release date: muestra solo el año en el que salió.
4. popularity: muestra si es popular, medianamente popular o si no lo es.
5. por ultimo añadi un poco de metadata.

## Cómo correr

pip install requests pymongo python-dotenv

## configura tu .env cons las credenciales de spoti

usa mpython main.py