import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import joblib

# --- Load + clean (verified earlier) ---
df = pd.read_csv("data/spotify_tracks.csv")
df = df.drop_duplicates(subset="track_id")
df = df[df["tempo"] > 0]

# --- Cluster on three features (option B) ---
cluster_features = ["danceability", "energy", "valence"]
X = df[cluster_features]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

k = 4
kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
kmeans.fit(X_scaled)

# --- Confirm the cluster -> mood mapping BEFORE we freeze it ---
df["cluster"] = kmeans.labels_
profile = df.groupby("cluster")[["danceability", "energy", "valence", "tempo"]].mean()
print("Cluster profiles (confirm these still match the labels below):")
print(profile.round(3))

mood_labels = {
    0: "Sad / mellow",
    1: "Happy / upbeat",
    2: "Chill / laid-back",
    3: "Intense / dark",
}

# --- Bundle everything the API needs into ONE artifact ---
artifact = {
    "model": kmeans,
    "scaler": scaler,
    "features": cluster_features,
    "labels": mood_labels,
}
joblib.dump(artifact, "mood_model.joblib")
print("\nSaved mood_model.joblib")

# --- Round-trip test: reload from disk and predict, proving the file works ---
loaded = joblib.load("mood_model.joblib")
sample = df[cluster_features].iloc[[0]]              # first surviving track
sample_scaled = loaded["scaler"].transform(sample)
predicted = loaded["model"].predict(sample_scaled)[0]
print("\nRound-trip test:")
print("Track:", df.iloc[0]["track_name"], "—", df.iloc[0]["artists"])
print("Predicted mood:", loaded["labels"][predicted])