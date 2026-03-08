import requests
import base64

def get_access_token(client_id, client_secret):
    # Juntamos las credenciales y las codificamos
    credentials = f"{client_id}:{client_secret}"
    encoded = base64.b64encode(credentials.encode()).decode()

    response = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={
            "Authorization": f"Basic {encoded}",
            "Content-Type": "application/x-www-form-urlencoded"
        },
        data={"grant_type": "client_credentials"}
    )

    return response.json()["access_token"]

def extract_tracks(token, genre, limit=10):
    response = requests.get(
        "https://api.spotify.com/v1/search",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "q": f"genre:{genre}",
            "type": "track",
            "limit": limit
        }
    )
    data = response.json()
    return data["tracks"]["items"]                    

if __name__ == "__main__":
    token = get_access_token("2632dc3d22494863aec6816e34d6a71e", "dae01781744d451ea2254d4b3354e030")
    tracks = extract_tracks(token, "jazz")
    for track in tracks:
        print(track["name"], "-", track["artists"][0]["name"])