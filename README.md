# FrameFinder — AI Movie Recommender

FrameFinder is a small, portfolio-ready movie discovery app. It uses explainable content-based filtering to rank a local film catalog around genres, mood, runtime, and movies you already love. The interface is responsive, runs locally, and needs no account, API key, paid service, or network connection for recommendations.

## Run it locally

Requires Python 3.9 or later.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`). To run the focused recommender tests:

```powershell
python -m pytest -q
```

## How the AI works

1. Each movie's genres, moods, keywords, and short synopsis are combined into a text profile. Repeating genre and keyword tokens gives these structured fields extra influence.
2. Scikit-learn's TF-IDF vectorizer represents those profiles as weighted text features. Cosine similarity finds films with related content when viewers select movies they already like.
3. The ranking combines similarity with explicit genre and mood matches. Catalog rating is a small tie-breaker; an optional runtime limit is a hard filter. Already-loved titles are excluded.
4. Each result includes a readable match score and specific reasons, rather than presenting a recommendation as a black box.

This is **content-based ranking**, not a deep-learning or collaborative-filtering model. It does not learn from personal viewing histories, user accounts, or feedback.

## Data provenance

`data/movies.csv` contains 31 well-known films. Titles, years, runtimes, and ratings are approximate reference metadata assembled for this portfolio demo; the genres, mood labels, keywords, and concise plot descriptions were curated and written for the project. The catalog is illustrative, not an authoritative or licensed production database, and should not be treated as a source of definitive film facts. No poster images or third-party API data are downloaded. To extend the demo, add rows using the existing CSV columns and review source attribution and licensing before importing an external dataset.

## Evaluation and limitations

The focused test suite checks catalog validation, related-film retrieval, genre/mood preference ranking, runtime enforcement, exclusions, and clear errors for invalid input. Run it with `python -m pytest -q`.

There is no user-history dataset or ground-truth relevance benchmark here, so the project does not claim measured precision, recall, or personalized accuracy. The small hand-curated sample can overemphasize repeated words; mood labels and summaries are subjective; similar descriptions do not guarantee that a viewer will enjoy a film. A production system should use a properly licensed, larger catalog, collect consented feedback, evaluate on held-out user interactions with ranking metrics, and monitor coverage and popularity bias.

## Presenting it in an application or interview

- Describe the problem as **cold-start movie discovery**: useful recommendations without requiring a user's history.
- Walk through the feature design, TF-IDF representation, cosine similarity, preference weighting, runtime constraint, and human-readable explanations.
- Demo a few contrasting requests (for example, cozy animation under two hours versus a thoughtful science-fiction pick) and explain why ranking changes.
- Be transparent that this is a deterministic content-based prototype. Discuss how you would evaluate it with a licensed benchmark and evolve it with opt-in feedback or a hybrid ranking approach.
- You may adapt the project for your portfolio; accurately describe your own contributions and do not present the sample catalog as an official or licensed database.
