import pandas as pd
import pytest

from recommender import MovieRecommender, load_recommender


@pytest.fixture
def recommender():
    return load_recommender()


def test_catalog_loads_with_unique_movies_and_expected_fields(recommender):
    catalog = recommender.catalog

    assert len(catalog) >= 25
    assert catalog["title"].is_unique
    assert {"overview", "genres", "moods", "runtime", "rating"} <= set(catalog.columns)


def test_content_similarity_surfaces_related_science_fiction(recommender):
    picks = recommender.recommend(liked_titles=["Arrival"], limit=5)

    assert "Interstellar" in picks["title"].tolist()
    catalog = recommender.catalog.set_index("title")
    assert all("Science Fiction" in catalog.loc[title, "genres"] for title in picks["title"])
    assert picks.iloc[0]["score"] > picks.iloc[-1]["score"]
    assert any("Arrival" in reason for reasons in picks["reasons"] for reason in reasons)


def test_genre_and_mood_preferences_affect_ranking_and_explanations(recommender):
    picks = recommender.recommend(genres=["Animation"], mood="cozy", limit=5)

    assert picks.iloc[0]["title"] == "Kiki's Delivery Service"
    assert any("Animation" in reason for reason in picks.iloc[0]["reasons"])
    assert any("cozy" in reason for reason in picks.iloc[0]["reasons"])


def test_runtime_limit_is_a_hard_constraint_and_liked_titles_are_excluded(recommender):
    picks = recommender.recommend(liked_titles=["The Martian"], max_runtime=105)

    assert "The Martian" not in picks["title"].tolist()
    assert (picks["runtime"] <= 105).all()


def test_unknown_titles_and_invalid_limits_fail_explicitly(recommender):
    with pytest.raises(ValueError, match="Unknown movie title"):
        recommender.recommend(liked_titles=["Not in the catalog"])
    with pytest.raises(ValueError, match="limit"):
        recommender.recommend(limit=0)


def test_invalid_catalog_is_rejected():
    with pytest.raises(ValueError, match="missing columns"):
        MovieRecommender(pd.DataFrame([{"title": "Incomplete"}]))
