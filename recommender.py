"""Content-based movie recommendations with transparent ranking signals."""

from pathlib import Path
from typing import Iterable

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DEFAULT_CATALOG = Path(__file__).parent / "data" / "movies.csv"
REQUIRED_COLUMNS = {
    "title",
    "year",
    "genres",
    "moods",
    "runtime",
    "rating",
    "overview",
    "keywords",
}


def _tokens(value: str, separator: str = ";") -> set[str]:
    return {part.strip() for part in str(value).split(separator) if part.strip()}


class MovieRecommender:
    """Rank a local movie catalog by plot, genre, mood, and user preferences."""

    def __init__(self, movies: pd.DataFrame):
        missing = REQUIRED_COLUMNS.difference(movies.columns)
        if missing:
            raise ValueError(f"Movie catalog is missing columns: {', '.join(sorted(missing))}")
        if movies.empty:
            raise ValueError("Movie catalog must contain at least one movie.")

        self.movies = movies.copy().reset_index(drop=True)
        self.movies["title"] = self.movies["title"].astype(str)
        self._title_to_index = {
            title.casefold(): index for index, title in enumerate(self.movies["title"])
        }
        if len(self._title_to_index) != len(self.movies):
            raise ValueError("Movie titles must be unique.")

        feature_documents = self.movies.apply(
            lambda movie: " ".join(
                [
                    str(movie["genres"]).replace(",", " "),
                    str(movie["genres"]).replace(",", " "),
                    str(movie["moods"]).replace(",", " "),
                    str(movie["keywords"]).replace(";", " "),
                    str(movie["keywords"]).replace(";", " "),
                    str(movie["overview"]),
                ]
            ),
            axis=1,
        )
        self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self._vectors = self._vectorizer.fit_transform(feature_documents)
        self._similarities = cosine_similarity(self._vectors)

    @classmethod
    def from_csv(cls, path: str | Path = DEFAULT_CATALOG) -> "MovieRecommender":
        """Load the supplied UTF-8 CSV catalog or another compatible local catalog."""
        return cls(pd.read_csv(path))

    @property
    def catalog(self) -> pd.DataFrame:
        """Return a copy of the catalog so callers cannot mutate the model."""
        return self.movies.copy()

    @property
    def genres(self) -> list[str]:
        return sorted(
            {
                genre.strip()
                for value in self.movies["genres"]
                for genre in str(value).split(",")
                if genre.strip()
            }
        )

    @property
    def moods(self) -> list[str]:
        return sorted(
            {mood for value in self.movies["moods"] for mood in _tokens(value, ",")}
        )

    def recommend(
        self,
        *,
        genres: Iterable[str] = (),
        mood: str | None = None,
        max_runtime: int | None = None,
        liked_titles: Iterable[str] = (),
        limit: int = 8,
    ) -> pd.DataFrame:
        """Return ranked, explainable recommendations that respect the runtime cap."""
        if limit < 1:
            raise ValueError("limit must be at least 1.")

        selected_genres = {genre.strip().casefold() for genre in genres if genre.strip()}
        liked_indices = []
        for title in liked_titles:
            index = self._title_to_index.get(title.strip().casefold())
            if index is None:
                raise ValueError(f"Unknown movie title: {title}")
            liked_indices.append(index)
        liked_indices = list(dict.fromkeys(liked_indices))
        selected_mood = mood.strip().casefold() if mood else ""

        candidates = self.movies.copy()
        candidates["_index"] = range(len(candidates))
        candidates = candidates[~candidates["_index"].isin(liked_indices)]
        if max_runtime is not None:
            candidates = candidates[candidates["runtime"].astype(int) <= max_runtime]
        if candidates.empty:
            return candidates.drop(columns=["_index"]).assign(
                score=pd.Series(dtype=float), reasons=pd.Series(dtype=object)
            )

        active_weights = {"rating": 0.08}
        if liked_indices:
            active_weights["similarity"] = 0.55
        if selected_genres:
            active_weights["genre_match"] = 0.25
        if selected_mood and selected_mood != "any":
            active_weights["mood_match"] = 0.12
        weight_total = sum(active_weights.values())

        scored = []
        for _, movie in candidates.iterrows():
            index = int(movie["_index"])
            movie_genres = {genre.strip().casefold() for genre in str(movie["genres"]).split(",")}
            movie_moods = _tokens(movie["moods"], ",")
            signals = {
                "rating": max(0.0, min(1.0, (float(movie["rating"]) - 6.5) / 2.8)),
                "similarity": (
                    max(float(self._similarities[index, seed]) for seed in liked_indices)
                    if liked_indices
                    else 0.0
                ),
                "genre_match": (
                    len(selected_genres.intersection(movie_genres)) / len(selected_genres)
                    if selected_genres
                    else 0.0
                ),
                "mood_match": float(bool(selected_mood and selected_mood in movie_moods)),
            }
            score = sum(signals[key] * weight for key, weight in active_weights.items()) / weight_total
            reasons = self._explanations(
                movie, selected_genres, selected_mood, liked_indices, index, signals
            )
            scored.append((index, score, reasons))

        scores = {index: (score, reasons) for index, score, reasons in scored}
        candidates["score"] = candidates["_index"].map(lambda index: scores[index][0] * 100)
        candidates["reasons"] = candidates["_index"].map(lambda index: scores[index][1])
        return (
            candidates.sort_values(["score", "rating", "title"], ascending=[False, False, True])
            .head(limit)
            .drop(columns=["_index"])
            .reset_index(drop=True)
        )

    def _explanations(
        self,
        movie: pd.Series,
        selected_genres: set[str],
        selected_mood: str,
        liked_indices: list[int],
        index: int,
        signals: dict[str, float],
    ) -> list[str]:
        reasons = []
        movie_genres = {genre.strip() for genre in str(movie["genres"]).split(",")}
        matching_genres = sorted(
            (genre for genre in movie_genres if genre.casefold() in selected_genres),
            key=str.casefold,
        )
        if matching_genres:
            reasons.append(f"Matches your {', '.join(matching_genres)} genre taste")
        if selected_mood and selected_mood in _tokens(movie["moods"], ","):
            reasons.append(f"Fits your {selected_mood} mood")
        if liked_indices and signals["similarity"] > 0:
            nearest = max(liked_indices, key=lambda seed: self._similarities[index, seed])
            reasons.append(f"Shares themes with {self.movies.iloc[nearest]['title']}")
        if not reasons:
            reasons.append("A highly rated pick from the collection")
        return reasons


def load_recommender(path: str | Path = DEFAULT_CATALOG) -> MovieRecommender:
    """Convenience loader used by the Streamlit application."""
    return MovieRecommender.from_csv(path)
