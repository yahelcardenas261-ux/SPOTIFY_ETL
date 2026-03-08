from datetime import datetime, timezone

def categorize_popularity(popularity):
    if popularity >= 70:
        return "High"
    elif popularity >= 40:
        return "Medium"
    else:
         return "Low"

def transform(tracks):
    cleaned = []

    for track in tracks:
        transformed = {
            "name": track["name"].strip().lower(),
            "artist": track["artists"][0]["name"].strip().lower(), #strip quita los espacios al inicio y final del texto
            "duration_min": round(track["duration_ms"] / 60000, 2),   #Convertimos a minutos
            "popularity": track.get("popularity", 0), #Si no existe la clave "popularity", asignamos 0 por defecto.
            "release_year": track["album"]["release_date"][0:4], #indica que solo queremos el año.
            "processed_at": datetime.now(timezone.utc),
            "source": "Spotify API",
            "popularity_category": categorize_popularity(track.get("popularity", 0))
        }
        cleaned.append(transformed)

    return cleaned
    
if __name__ == "__main__":
    # Datos de prueba falsos para probar la transformación
    fake_tracks = [
        {
            "name": "  From The Start  ",
            "artists": [{"name": "Laufey"}],
            "duration_ms": 169573,
            "popularity": 85,
            "album": {"release_date": "2023-09-08"}
        }
    ]
    result = transform(fake_tracks)
    print(result)