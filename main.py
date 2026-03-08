from pymongo import MongoClient
from extract import get_access_token, extract_tracks
from transform import transform
from load import load_raw, load_clean

def run_pipeline(genre, token, db):
    print(f"Ejecutando pipeline para el género: {genre}")
    tracks = extract_tracks(token, genre)
    load_raw(tracks, db)
    clean_tracks = transform(tracks)
    load_clean(clean_tracks, db)

if __name__ == "__main__":
    #conectar a mongoDB
    client = MongoClient("mongodb://localhost:27017/")
    db = client["spotify_etl"]
    #obtener el access token
    token = get_access_token("2632dc3d22494863aec6816e34d6a71e", "dae01781744d451ea2254d4b3354e030")
    #ejecutar el pipeline para el género "jazz"
    run_pipeline("jazz", token, db)
    #ejecutar el pipeline para el género "rock"
    run_pipeline("rock", token, db)
    #ejecutar el pipeline para el género "pop"
    run_pipeline("pop", token, db)
    print("Pipeline ejecutado con éxito para todos los géneros.")

