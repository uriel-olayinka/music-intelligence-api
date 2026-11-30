# Music Intelligence API

A FastAPI service that looks up tracks and predicts their mood using a k-means model trained on audio features from ~89k songs.

## Features
- `GET /track/{name}`: look up a track (optional `?artist=` filter)
- `GET /track/{name}/mood`: predict mood from danceability, energy and valence
- `GET /artist/{name}`: list an artist's tracks
- `GET /history`: recent searches, stored in PostgreSQL

## Design decisions
- **No live Spotify dependency.** The project originally used the Spotify Web API. Spotify first blocked its audio-features endpoint for new apps, then started requiring Premium for developer-mode apps. I redesigned the API to run on a local dataset ([Kaggle Spotify Tracks Dataset](https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset)), which also makes it free to run and easy to test.
- **Feature selection.** Tempo was tested in clustering but grouped songs by speed rather than mood, so the model uses danceability, energy and valence only.

## Tech stack
FastAPI, PostgreSQL, SQLAlchemy, scikit-learn, pandas, Docker Compose

## Run it
```bash
docker compose up --build
```
Then open http://localhost:8000/docs