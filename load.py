from datetime import datetime, timezone


def load_raw(tracks,db):
    collection = db["raw_tracks"]
    for track in tracks:
        track["ingested_at"] = datetime.now(timezone.utc)
    result = collection.insert_many(tracks)
    print(f"RAW:{len(result.inserted_ids)}documentos guardados")

def load_clean(tracks, db):
    collection = db["clean_tracks"]
    result = collection.insert_many(tracks)
    print(f"CLEAN:{len(result.inserted_ids)}documentos guardados")