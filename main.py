from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from database import init_db, SessionLocal
from models import SearchHistory
import joblib
import pandas as pd

mood_artifact = joblib.load("mood_model.joblib")
mood_features_df = pd.read_csv("track_features.csv")

load_dotenv()
init_db()

app = FastAPI()


def find_track(track_name: str, artist: str | None = None):
    # Returns the best-matching track row from the dataset, or None if nothing matches
    name = track_name.lower().strip()
    names = mood_features_df["track_name"].str.lower()

    matches = mood_features_df[names == name]
    if matches.empty:
        matches = mood_features_df[names.str.contains(name, regex=False, na=False)]

    if artist:
        artist_col = matches["artists"].str.lower()
        matches = matches[artist_col.str.contains(artist.lower().strip(), regex=False, na=False)]

    if matches.empty:
        return None
    return matches.iloc[0]


def save_search(query_type: str, query_value: str, result_name: str, track_id: str | None):
    # Saves one search to the history table
    db = SessionLocal()
    db.add(SearchHistory(
        query_type=query_type,
        query_value=query_value,
        result_name=result_name,
        spotify_id=track_id,
    ))
    db.commit()
    db.close()


@app.get("/")
def root():
    # Health check
    return {"message": "Music API is alive"}


@app.get("/track/{track_name}")
def search_track(track_name: str, artist: str | None = None):
    # Looks up a track in the dataset and returns its details
    track = find_track(track_name, artist)
    if track is None:
        raise HTTPException(status_code=404, detail=f"No track found matching '{track_name}'")

    save_search("track", track_name, track["track_name"], track["track_id"])

    return {
        "name": track["track_name"],
        "artists": track["artists"].split(";"),
        "spotify_id": track["track_id"],
        "tempo": float(track["tempo"]),
    }


@app.get("/track/{track_name}/mood")
def predict_mood(track_name: str, artist: str | None = None):
    # Predicts a track's mood using the saved k-means model
    track = find_track(track_name, artist)
    if track is None:
        raise HTTPException(status_code=404, detail=f"No track found matching '{track_name}'")

    features = mood_artifact["features"]
    X = pd.DataFrame([track[features].astype(float)])
    X_scaled = mood_artifact["scaler"].transform(X)
    cluster = int(mood_artifact["model"].predict(X_scaled)[0])

    return {
        "name": track["track_name"],
        "artists": track["artists"].split(";"),
        "spotify_id": track["track_id"],
        "mood": mood_artifact["labels"][cluster],
        "cluster": cluster,
        "features": {
            "danceability": float(track["danceability"]),
            "energy": float(track["energy"]),
            "valence": float(track["valence"]),
            "tempo": float(track["tempo"]),
        },
    }


@app.get("/artist/{artist_name}")
def search_artist(artist_name: str):
    # Lists tracks in the dataset by a given artist
    artist_col = mood_features_df["artists"].str.lower()
    matches = mood_features_df[artist_col.str.contains(artist_name.lower().strip(), regex=False, na=False)]
    if matches.empty:
        raise HTTPException(status_code=404, detail=f"No artist found matching '{artist_name}'")

    save_search("artist", artist_name, artist_name, None)

    return {
        "artist": artist_name,
        "track_count": len(matches),
        "tracks": matches["track_name"].head(20).tolist(),
    }


@app.get("/history")
def get_history():
    # Returns the 20 most recent searches
    db = SessionLocal()
    entries = db.query(SearchHistory).order_by(SearchHistory.searched_at.desc()).limit(20).all()
    db.close()

    return [
        {
            "query_type": e.query_type,
            "query_value": e.query_value,
            "result_name": e.result_name,
            "spotify_id": e.spotify_id,
            "searched_at": e.searched_at,
        }
        for e in entries
    ]