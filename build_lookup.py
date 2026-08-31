import pandas as pd

# Same load + clean as training, so the lookup contains exactly the
# tracks the model was trained on — no more, no less.
df = pd.read_csv("data/spotify_tracks.csv")
df = df.drop_duplicates(subset="track_id")
df = df[df["tempo"] > 0]

# Keep the columns the endpoint needs: identifiers to match a searched
# track, and the 3 features the model predicts from (tempo for display).
lookup = df[["track_id", "artists", "track_name",
             "danceability", "energy", "valence", "tempo"]]

lookup.to_csv("track_features.csv", index=False)
print("Saved track_features.csv with", len(lookup), "tracks")