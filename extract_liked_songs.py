import os
import sys
import pandas as pd
import spotipy
import spotipy.util as spotipy_util
import spotipy.oauth2 as spotipy_oauth2
from urllib.parse import urlparse

# Monkeypatch spotipy's get_host_port to support IPv6 loopback [::1] redirect URIs
def custom_get_host_port(netloc):
    parsed = urlparse("http://" + netloc)
    return parsed.hostname or "", parsed.port

spotipy_util.get_host_port = custom_get_host_port
spotipy_oauth2.get_host_port = custom_get_host_port

from spotipy.oauth2 import SpotifyOAuth

def load_env_credentials(filepath="credentials.env"):
    """Loads Spotify credentials from credentials.env if it exists."""
    credentials = {}
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    credentials[key.strip()] = val.strip()
    return credentials

def main():
    print("=== Spotify Liked Songs Extractor ===")
    
    # 1. Load credentials
    creds = load_env_credentials()
    client_id = creds.get("SPOTIFY_CLIENT_ID")
    client_secret = creds.get("SPOTIFY_CLIENT_SECRET")
    redirect_uri = creds.get("SPOTIFY_REDIRECT_URI", "http://[::1]:8080/callback")
    
    if not client_id or not client_secret:
        print("Error: No se encontraron SPOTIFY_CLIENT_ID o SPOTIFY_CLIENT_SECRET en credentials.env")
        sys.exit(1)
        
    print(f"Usando Client ID: {client_id[:6]}...")
    print(f"Usando Redirect URI: {redirect_uri}")
    print("Nota: Asegúrate de que esta URL esté registrada exactamente igual en tu panel de Spotify Developer.")

    # 2. Authenticate
    scope = "user-library-read"
    auth_manager = SpotifyOAuth(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
        scope=scope,
        open_browser=False  # Set to False so it outputs the URL to console if headless
    )
    
    sp = spotipy.Spotify(auth_manager=auth_manager)
    
    # 3. Extract Liked Tracks
    print("\nObteniendo tus canciones con 'like'...")
    try:
        results = sp.current_user_saved_tracks(limit=50)
    except Exception as e:
        print(f"Error al autenticar u obtener canciones: {e}")
        print("\nSi el error es de REDIRECT_URI, verifica que la URL coincide exactamente con la registrada.")
        sys.exit(1)
        
    items = results['items']
    print(f"Descargadas {len(items)} canciones...")
    
    while results['next']:
        results = sp.next(results)
        items.extend(results['items'])
        print(f"Descargadas {len(items)} canciones...", end="\r")
    print(f"\n¡Total de canciones obtenidas: {len(items)}!")

    # 4. Extract unique Artist IDs to fetch genres in batch
    artist_ids = set()
    for item in items:
        track = item['track']
        if track and track['artists']:
            for artist in track['artists']:
                if artist.get('id'):
                    artist_ids.add(artist['id'])
                    
    print(f"Obteniendo géneros para {len(artist_ids)} artistas únicos...")
    artist_genres = {}
    artist_ids_list = list(artist_ids)
    
    # Spotify allows querying 50 artists at a time
    has_error = False
    for i in range(0, len(artist_ids_list), 50):
        chunk = artist_ids_list[i:i+50]
        try:
            artists_data = sp.artists(chunk)
            for artist in artists_data['artists']:
                if artist:
                    artist_genres[artist['id']] = artist.get('genres', [])
        except Exception as e:
            has_error = True
            # Gracefully populate with empty lists for this chunk
            for artist_id in chunk:
                artist_genres[artist_id] = []
        print(f"Procesados {min(i+50, len(artist_ids_list))}/{len(artist_ids_list)} artistas...", end="\r")
    
    if has_error:
        print("\nNota: Algunos géneros no pudieron obtenerse debido a restricciones de acceso (403 Forbidden).")
        print("El script continuará usando el nombre de los artistas, canciones y álbumes para clasificar.")
    else:
        print("\n¡Géneros de artistas obtenidos con éxito!")

    # 5. Build final dataset
    songs_data = []
    for item in items:
        added_at = item.get('added_at')
        track = item.get('track')
        if not track:
            continue
            
        # Get primary artist info
        primary_artist = track['artists'][0] if track['artists'] else None
        artist_id = primary_artist['id'] if primary_artist else ""
        artist_name = primary_artist['name'] if primary_artist else ""
        
        # Get all artists names combined
        all_artists = ", ".join([a['name'] for a in track['artists']])
        
        # Genres of the primary artist
        genres = artist_genres.get(artist_id, [])
        genres_str = ";".join(genres)
        
        songs_data.append({
            "track_id": track.get("id"),
            "track_name": track.get("name"),
            "artist_name": artist_name,
            "all_artists": all_artists,
            "artist_id": artist_id,
            "artist_genres": genres_str,
            "album_name": track.get("album", {}).get("name") if track.get("album") else "",
            "album_release_date": track.get("album", {}).get("release_date") if track.get("album") else "",
            "added_at": added_at,
            "popularity": track.get("popularity"),
            "duration_ms": track.get("duration_ms")
        })

    # Save to CSV
    df = pd.DataFrame(songs_data)
    output_file = "liked_songs_original.csv"
    df.to_csv(output_file, index=False, encoding="utf-8")
    print(f"\n¡Éxito! Canciones guardadas en '{output_file}' ({len(df)} filas).")

if __name__ == "__main__":
    main()
