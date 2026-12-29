"""FrameFinder: a small, explainable movie discovery app."""

from html import escape

import streamlit as st

from recommender import load_recommender


st.set_page_config(
    page_title="FrameFinder — Find your next favorite",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = {
    "science fiction": ("#142b42", "#73d6cf"),
    "drama": ("#392542", "#efb5b2"),
    "comedy": ("#493221", "#ffd27a"),
    "adventure": ("#163a35", "#9ee3ae"),
    "animation": ("#31264b", "#d0b8ff"),
    "thriller": ("#3c202a", "#f0a4a4"),
    "mystery": ("#262b40", "#a9c1ff"),
}

st.markdown(
    """
    <style>
    :root { --ink: #f4f2ed; --muted: #a6a49e; --lime: #c7f36b; }
    .stApp { background: #10120f; color: var(--ink); font-family: 'Aptos', 'Segoe UI', sans-serif; }
    [data-testid="stSidebar"] { background: #171916; border-right: 1px solid #2b2e29; }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: var(--ink); }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label { color: #c3c2ba; }
    .block-container { padding-top: 2.4rem; padding-bottom: 3rem; max-width: 1440px; }
    h1, h2, h3 { letter-spacing: -0.03em; }
    .eyebrow { color: var(--lime); text-transform: uppercase; font-size: .72rem; font-weight: 700; letter-spacing: .16em; }
    .hero-title { font-family: Georgia, serif; font-size: clamp(2.5rem, 5vw, 4.1rem); line-height: 1.05; letter-spacing: -.04em; margin: .5rem 0 .75rem; }
    .hero-copy { color: #aaa9a2; max-width: 650px; font-size: 1.03rem; line-height: 1.7; }
    .metric { background: #191c18; border: 1px solid #2b2e29; border-radius: 14px; padding: 15px 18px; }
    .metric-label { color: #96968e; font-size: .72rem; text-transform: uppercase; letter-spacing: .11em; }
    .metric-value { font-size: 1.15rem; font-weight: 700; margin-top: 5px; }
    .section-title { font-family: Georgia, serif; font-size: 1.8rem; margin: 1.8rem 0 .3rem; }
    .section-copy { color: #9d9d95; font-size: .9rem; margin-bottom: 1.1rem; }
    .movie-card { background: #191c18; border: 1px solid #2d302a; border-radius: 16px; overflow: hidden; margin-bottom: 1.1rem; transition: transform .2s ease, border-color .2s ease; }
    .movie-card:hover { transform: translateY(-3px); border-color: #657d3c; }
    .poster { height: 214px; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; position: relative; overflow: hidden; }
    .poster:after { content: ''; position: absolute; inset: 0; background: radial-gradient(circle at 82% 20%, rgba(255,255,255,.2), transparent 28%), linear-gradient(145deg, transparent 30%, rgba(0,0,0,.6)); }
    .poster-mark, .poster-title { position: relative; z-index: 1; }
    .poster-mark { font-size: .69rem; letter-spacing: .17em; text-transform: uppercase; opacity: .85; }
    .poster-title { font-family: Georgia, serif; font-size: 1.55rem; line-height: 1.1; max-width: 95%; text-shadow: 0 2px 10px #0007; }
    .movie-info { padding: 15px 16px 17px; }
    .movie-meta { color: #aaa9a2; font-size: .78rem; margin-bottom: 9px; }
    .movie-overview { color: #d4d2cb; font-size: .86rem; line-height: 1.55; min-height: 67px; }
    .score-pill { float: right; color: #d6f994; background: #2a3820; border-radius: 999px; padding: 4px 9px; font-size: .72rem; font-weight: 700; }
    .reason { display: inline-block; border: 1px solid #41483a; background: #20251c; border-radius: 999px; color: #d7e8bc; padding: 5px 9px; font-size: .68rem; margin: 3px 3px 0 0; }
    .empty-state { background: #191c18; border: 1px dashed #464a41; border-radius: 16px; padding: 28px; color: #bbb9b1; }
    .stButton > button[kind="primary"] { background: var(--lime); color: #161a12; border: 0; font-weight: 700; }
    hr { border-color: #2d302a; }
    </style>
    """,
    unsafe_allow_html=True,
)

recommender = load_recommender()
catalog = recommender.catalog

with st.sidebar:
    st.markdown("<div class='eyebrow'>Your taste, your call</div>", unsafe_allow_html=True)
    st.title("Make it a movie night")
    st.caption("A few hints help us find a film that feels right.")
    selected_genres = st.multiselect(
        "Genres you're in the mood for",
        options=recommender.genres,
        help="Pick any genres you like; matching titles rise to the top.",
    )
    selected_mood = st.selectbox(
        "Set the mood",
        options=["Any mood"] + recommender.moods,
    )
    liked_titles = st.multiselect(
        "Movies you already love",
        options=catalog["title"].tolist(),
        help="We'll look for titles with similar themes and story details.",
    )
    runtime_limit_enabled = st.checkbox("Set a runtime limit")
    runtime_limit = (
        st.slider("Maximum runtime", min_value=90, max_value=210, value=120, step=5, format="%d min")
        if runtime_limit_enabled
        else None
    )
    st.markdown("---")
    st.caption("Recommendations run locally from a small, hand-curated catalog. No account or movie API needed.")

st.markdown("<div class='eyebrow'>FrameFinder &nbsp;·&nbsp; a thoughtful movie matchmaker</div>", unsafe_allow_html=True)
st.markdown("<div class='hero-title'>Find the film<br>that feels like <em>tonight.</em></div>", unsafe_allow_html=True)
st.markdown(
    "<div class='hero-copy'>Tell us what you love, how you feel, or how much time you have. "
    "FrameFinder reads each film's themes and story, then shows you why every pick made the list.</div>",
    unsafe_allow_html=True,
)

runtime_label = f"Under {runtime_limit} min" if runtime_limit else "Any length"
mood_label = selected_mood if selected_mood != "Any mood" else "Open to anything"
metric_columns = st.columns(3)
for column, label, value in zip(
    metric_columns,
    ["IN YOUR COLLECTION", "YOUR MOOD", "TONIGHT'S TIME"],
    [f"{len(catalog)} films", mood_label, runtime_label],
):
    column.markdown(
        f"<div class='metric'><div class='metric-label'>{escape(label)}</div>"
        f"<div class='metric-value'>{escape(value)}</div></div>",
        unsafe_allow_html=True,
    )

recommendations = recommender.recommend(
    genres=selected_genres,
    mood=None if selected_mood == "Any mood" else selected_mood,
    max_runtime=runtime_limit,
    liked_titles=liked_titles,
)

st.markdown("<div class='section-title'>Picked for you</div>", unsafe_allow_html=True)
st.markdown(
    f"<div class='section-copy'>A little algorithm, a lot of story. "
    f"Showing {len(recommendations)} picks from {len(catalog)} films.</div>",
    unsafe_allow_html=True,
)

if recommendations.empty:
    st.markdown(
        "<div class='empty-state'>No films fit that runtime. Try increasing your limit or switching it off.</div>",
        unsafe_allow_html=True,
    )
else:
    for start in range(0, len(recommendations), 3):
        columns = st.columns(3, gap="large")
        for column, (_, movie) in zip(columns, recommendations.iloc[start : start + 3].iterrows()):
            genres = [genre.strip() for genre in movie["genres"].split(",")]
            background, accent = PALETTE.get(genres[0].casefold(), ("#292e38", "#c7d5ef"))
            title = escape(str(movie["title"]))
            reasons = "".join(
                f"<span class='reason'>{escape(reason)}</span>" for reason in movie["reasons"]
            )
            card = (
                "<div class='movie-card'>"
                f"<div class='poster' style='background:linear-gradient(135deg,{background},{accent}33 58%,#141613)'>"
                f"<div class='poster-mark'>FrameFinder &nbsp;·&nbsp; {int(movie['year'])}</div>"
                f"<div class='poster-title'>{title}</div></div>"
                "<div class='movie-info'>"
                f"<span class='score-pill'>{movie['score']:.0f}% match</span>"
                f"<div class='movie-meta'>{escape(' · '.join(genres))} &nbsp;·&nbsp; "
                f"{int(movie['runtime'])} min &nbsp;·&nbsp; ★ {float(movie['rating']):.1f}</div>"
                f"<div class='movie-overview'>{escape(str(movie['overview']))}</div>"
                f"<div>{reasons}</div></div></div>"
            )
            column.markdown(card, unsafe_allow_html=True)

st.markdown("---")
with st.expander("How FrameFinder makes its picks"):
    st.write(
        "It turns each movie's genres, mood, keywords, and original short synopsis into TF-IDF "
        "text vectors. Cosine similarity finds films with related content; your chosen genres and "
        "mood add transparent preference signals, and ratings provide a small tie-breaker. "
        "Already-loved titles are excluded, and runtime limits are enforced."
    )
    st.caption(
        "This is a content-based demo, not a trained preference model: it does not learn from "
        "viewing history or infer personal taste. See README for data notes and evaluation."
    )
