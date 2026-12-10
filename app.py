import html
from concurrent.futures import ThreadPoolExecutor

import requests
import streamlit as st

# =============================
# CONFIG
# =============================
API_BASE = "https://movie-rec-466x.onrender.com" or "http://127.0.0.1:8000"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(
    page_title="NextWatch • Watch what's next",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CATEGORY_LABELS = {
    "trending": "Trending Now",
    "popular": "Popular",
    "top_rated": "Top Rated",
    "now_playing": "Now Playing",
    "upcoming": "Coming Soon",
}
NAV_ITEMS = ["home"] + list(CATEGORY_LABELS.keys())
NAV_LABELS = {"home": "Home", **CATEGORY_LABELS}

# =============================
# STYLES (Streaming-app look: deep navy, blue→violet accent, rails)
# =============================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b0e17;
    --surface: #151a2b;
    --surface-2: #1c2338;
    --line: rgba(255, 255, 255, 0.08);
    --text: #f2f4fa;
    --muted: #8d95ad;
    --blue: #1f80e0;
    --violet: #6d3df0;
    --grad: linear-gradient(90deg, #1f80e0 0%, #6d3df0 100%);
}

html, body, [class*="css"], .stApp {
    font-family: 'Figtree', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg) !important;
    color: var(--text) !important;
}

/* Hide Streamlit chrome */
[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer { display: none !important; }

[data-testid="stHeader"] { background: transparent !important; height: 0 !important; }

.block-container {
    padding: 1rem 2.2rem 5rem 2.2rem !important;
    max-width: 1600px;
}

h1, h2, h3, h4, p, label { color: var(--text) !important; }
a { text-decoration: none !important; }

/* ---------- Top navigation ---------- */
.brand {
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 2.6rem;
    background: var(--grad);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    display: inline-block;
}
.brand-link { display: inline-block; }

/* Radio -> nav tabs */
.stRadio > label { display: none !important; }
.stRadio div[role="radiogroup"] {
    display: flex;
    flex-wrap: nowrap;
    gap: 0.4rem;
    overflow-x: auto;
    scrollbar-width: none;
}
.stRadio div[role="radiogroup"] label {
    background: transparent;
    padding: 0.45rem 0.9rem;
    border-radius: 8px;
    cursor: pointer;
    white-space: nowrap;
    transition: background 0.15s ease;
}
.stRadio div[role="radiogroup"] label > div:first-child { display: none !important; }
.stRadio div[role="radiogroup"] label p {
    color: var(--muted) !important;
    font-weight: 600;
    font-size: 0.95rem;
    margin: 0;
}
.stRadio div[role="radiogroup"] label:hover { background: var(--surface); }
.stRadio div[role="radiogroup"] label:hover p { color: var(--text) !important; }
.stRadio div[role="radiogroup"] label:has(input:checked) { background: var(--surface-2); }
.stRadio div[role="radiogroup"] label:has(input:checked) p { color: #fff !important; font-weight: 700; }

/* Search box */
.stTextInput > div > div > input {
    background: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--line) !important;
    border-radius: 999px !important;
    padding: 0.55rem 1.1rem !important;
}
.stTextInput > div > div > input::placeholder { color: var(--muted) !important; }
.stTextInput > div > div > input:focus {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 2px rgba(31, 128, 224, 0.28) !important;
}
.stTextInput > div > div { background: transparent !important; border: none !important; }

/* ---------- Hero banner ---------- */
.hero {
    position: relative;
    width: 100%;
    height: 440px;
    border-radius: 18px;
    overflow: hidden;
    margin: 0.8rem 0 1.8rem 0;
    background: linear-gradient(120deg, #1a2140, #0b0e17);
}
.hero img.hero-bg {
    position: absolute; inset: 0;
    width: 100%; height: 100%;
    object-fit: cover;
    object-position: center 20%;
}
.hero::after {
    content: "";
    position: absolute; inset: 0;
    background:
        linear-gradient(90deg, rgba(11,14,23,0.96) 0%, rgba(11,14,23,0.7) 38%, rgba(11,14,23,0.05) 75%),
        linear-gradient(0deg, rgba(11,14,23,1) 0%, rgba(11,14,23,0) 38%);
}
.hero-content {
    position: absolute; z-index: 2;
    left: 2.6rem; bottom: 2.4rem;
    max-width: 560px;
}
.hero-tag { color: #9cc4f5; font-weight: 700; font-size: 0.9rem; margin-bottom: 0.5rem; }
.hero-title { font-size: 2.8rem; font-weight: 800; line-height: 1.08; letter-spacing: -0.02em; margin: 0 0 0.7rem 0; color: #fff; }
.hero-overview {
    color: #c3c9dc; font-size: 0.98rem; line-height: 1.55;
    display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;
    margin-bottom: 1.2rem;
}

.btn-primary {
    display: inline-block;
    background: var(--grad);
    color: #fff !important;
    font-weight: 700;
    font-size: 0.98rem;
    padding: 0.7rem 1.7rem;
    border-radius: 10px;
    transition: transform 0.15s ease, filter 0.15s ease;
}
.btn-primary:hover { transform: scale(1.04); filter: brightness(1.1); }
.btn-ghost {
    display: inline-block;
    background: rgba(255,255,255,0.1);
    color: #fff !important;
    font-weight: 600;
    font-size: 0.92rem;
    padding: 0.55rem 1.2rem;
    border-radius: 10px;
    border: 1px solid var(--line);
}
.btn-ghost:hover { background: rgba(255,255,255,0.18); }

/* ---------- Rails & grids ---------- */
.row-head { font-size: 1.25rem; font-weight: 700; margin: 1.6rem 0 0.8rem 0; color: #fff; }

.rail {
    display: flex;
    gap: 14px;
    overflow-x: auto;
    padding: 6px 2px 14px 2px;
    scroll-snap-type: x proximity;
    scrollbar-width: thin;
    scrollbar-color: #2a3350 transparent;
}
.rail::-webkit-scrollbar { height: 6px; }
.rail::-webkit-scrollbar-thumb { background: #2a3350; border-radius: 6px; }
.rail .card { flex: 0 0 172px; scroll-snap-align: start; }

.grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(168px, 1fr));
    gap: 22px 14px;
}

.card { display: block; color: var(--text) !important; }
.poster {
    position: relative;
    aspect-ratio: 2 / 3;
    border-radius: 10px;
    overflow: hidden;
    background: var(--surface);
    border: 1px solid var(--line);
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.poster img { width: 100%; height: 100%; object-fit: cover; display: block; }
.card:hover .poster {
    transform: scale(1.05);
    border-color: rgba(255,255,255,0.4);
    box-shadow: 0 14px 30px rgba(0,0,0,0.55);
}
.no-poster {
    width: 100%; height: 100%;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    gap: 0.3rem; color: var(--muted); font-size: 0.82rem;
    background: linear-gradient(145deg, #151a2b, #212a45);
}
.ctitle {
    margin-top: 0.55rem;
    font-size: 0.88rem; font-weight: 600; line-height: 1.2rem;
    color: #dfe3f0;
    display: -webkit-box; -webkit-line-clamp: 1; -webkit-box-orient: vertical; overflow: hidden;
}

/* ---------- Details ---------- */
.detail-hero {
    position: relative;
    width: 100%;
    min-height: 520px;
    border-radius: 18px;
    overflow: hidden;
    margin: 0.8rem 0 1rem 0;
    background: linear-gradient(120deg, #1a2140, #0b0e17);
}
.detail-hero img.hero-bg {
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; object-position: center 20%;
}
.detail-hero::after {
    content: "";
    position: absolute; inset: 0;
    background:
        linear-gradient(90deg, rgba(11,14,23,0.97) 0%, rgba(11,14,23,0.82) 45%, rgba(11,14,23,0.25) 100%),
        linear-gradient(0deg, rgba(11,14,23,1) 0%, rgba(11,14,23,0) 30%);
}
.detail-inner {
    position: relative; z-index: 2;
    display: flex; gap: 2.2rem; align-items: flex-end;
    padding: 2.4rem 2.6rem;
    min-height: 520px;
}
.detail-poster {
    flex: 0 0 230px;
    border-radius: 12px; overflow: hidden;
    border: 1px solid var(--line);
    box-shadow: 0 18px 40px rgba(0,0,0,0.6);
    aspect-ratio: 2 / 3;
    background: var(--surface);
}
.detail-poster img { width: 100%; height: 100%; object-fit: cover; display: block; }
.detail-info { flex: 1; min-width: 0; padding-bottom: 0.4rem; }
.detail-title { font-size: 2.6rem; font-weight: 800; letter-spacing: -0.02em; line-height: 1.1; margin: 0 0 0.8rem 0; color: #fff; }
.detail-overview { color: #c3c9dc; line-height: 1.7; font-size: 1rem; max-width: 720px; margin-top: 1rem; }

.chip {
    display: inline-block;
    background: rgba(255,255,255,0.1);
    border: 1px solid var(--line);
    color: #e6e9f4 !important;
    padding: 0.28rem 0.8rem;
    border-radius: 999px;
    font-size: 0.8rem; font-weight: 600;
    margin: 0 0.4rem 0.4rem 0;
}
.chip-genre { background: rgba(31,128,224,0.16); border-color: rgba(31,128,224,0.45); color: #bcd9fa !important; }

/* Fixed bottom crossbar */
.crossbar {
    position: fixed;
    left: 0; bottom: 0;
    width: 100%;
    z-index: 999;
    background: rgba(11, 14, 23, 0.9);
    backdrop-filter: blur(14px);
    border-top: 1px solid var(--line);
    padding: 0.6rem 1.5rem;
    text-align: center;
    font-size: 0.88rem;
    font-weight: 600;
    color: #dfe3f0;
}
.crossbar b { background: var(--grad); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 800; }

.msg {
    background: var(--surface); border: 1px solid var(--line);
    border-radius: 12px; padding: 1.1rem 1.3rem; color: #c3c9dc; margin: 1rem 0;
}

@media (max-width: 760px) {
    .block-container { padding: 0.8rem 1rem 3rem 1rem !important; }
    .hero { height: 380px; }
    .hero-title { font-size: 2rem; }
    .hero-content { left: 1.3rem; right: 1.3rem; bottom: 1.5rem; }
    .detail-inner { flex-direction: column; align-items: flex-start; padding: 1.4rem; }
    .detail-poster { flex-basis: auto; width: 150px; }
    .detail-title { font-size: 1.8rem; }
    .rail .card { flex-basis: 132px; }
}

@media (prefers-reduced-motion: reduce) {
    .poster, .btn-primary { transition: none; }
}
</style>
""",
    unsafe_allow_html=True,
)

# Fixed bottom crossbar (position: fixed, so it shows on every view)
st.markdown(
    '<div class="crossbar">Built with ❤️ <b>prit</b></div>',
    unsafe_allow_html=True,
)

# =============================
# STATE + ROUTING
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"  # home | details
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None
if "current_nav" not in st.session_state:
    st.session_state.current_nav = "home"

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except ValueError:
        pass


def go_home_state():
    st.session_state.view = "home"
    st.query_params["view"] = "home"
    if "id" in st.query_params:
        del st.query_params["id"]


# =============================
# API HELPERS
# =============================
def _raw_get(path: str, params: dict | None = None):
    """Plain HTTP call. Safe to run in worker threads (no Streamlit calls)."""
    r = requests.get(f"{API_BASE}{path}", params=params, timeout=45)
    if r.status_code >= 400:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    return r.json()


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get(path: str, params: dict | None = None):
    # Raises on failure, and Streamlit never caches exceptions,
    # so a cold-start timeout isn't remembered for 2 minutes.
    return _raw_get(path, params)


def api_get_json(path: str, params: dict | None = None):
    try:
        return _cached_get(path, params), None
    except Exception as e:
        return None, f"Request failed: {e}"


@st.cache_data(ttl=120, show_spinner=False)
def load_home_bundle():
    """Fetch all category feeds in parallel, then the hero movie."""
    feeds = {}
    with ThreadPoolExecutor(max_workers=len(CATEGORY_LABELS)) as pool:
        futures = {
            key: pool.submit(_raw_get, "/home", {"category": key, "limit": 20})
            for key in CATEGORY_LABELS
        }
        for key, fut in futures.items():
            try:
                cards = fut.result()
                if cards:
                    feeds[key] = cards
            except Exception:
                pass  # skip a failed row, show the rest

    if not feeds:
        raise RuntimeError("No feeds could be loaded")

    hero_source = feeds.get("trending") or next(iter(feeds.values()))
    hero_id = hero_source[0].get("tmdb_id") or hero_source[0].get("id")
    hero = None
    if hero_id:
        try:
            hero = _raw_get(f"/movie/id/{int(hero_id)}")
            hero["_id"] = int(hero_id)
        except Exception:
            hero = None
    return feeds, hero


# =============================
# HTML BUILDERS (no indentation / blank lines -> safe inside st.markdown)
# =============================
def card_html(m: dict) -> str:
    tmdb_id = m.get("tmdb_id") or m.get("id")
    if not tmdb_id:
        return ""
    title = html.escape(m.get("title") or "Untitled")
    poster = m.get("poster_url")
    if not poster and m.get("poster_path"):
        poster = f"{TMDB_IMG}{m['poster_path']}"
    if poster:
        inner = f'<img src="{html.escape(poster)}" alt="{title}" loading="lazy"/>'
    else:
        inner = '<div class="no-poster"><span style="font-size:1.8rem;">🎬</span><span>No poster</span></div>'
    return (
        f'<a class="card" href="?view=details&amp;id={int(tmdb_id)}" target="_self" title="{title}">'
        f'<div class="poster">{inner}</div>'
        f'<div class="ctitle">{title}</div>'
        f"</a>"
    )


def render_rail(title: str, cards: list):
    if not cards:
        return
    items = "".join(card_html(c) for c in cards)
    st.markdown(
        f'<div class="row-head">{html.escape(title)}</div><div class="rail">{items}</div>',
        unsafe_allow_html=True,
    )


def render_grid(title: str, cards: list):
    if not cards:
        st.markdown('<div class="msg">No movies to show.</div>', unsafe_allow_html=True)
        return
    items = "".join(card_html(c) for c in cards)
    st.markdown(
        f'<div class="row-head">{html.escape(title)}</div><div class="grid">{items}</div>',
        unsafe_allow_html=True,
    )


def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") if isinstance(x.get("tmdb"), dict) else x
        tmdb_id = tmdb.get("tmdb_id") or tmdb.get("id")
        if tmdb_id:
            poster = tmdb.get("poster_url")
            if not poster and tmdb.get("poster_path"):
                poster = f"{TMDB_IMG}{tmdb['poster_path']}"
            cards.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": tmdb.get("title") or x.get("title") or "Untitled",
                    "poster_url": poster,
                }
            )
    return cards


def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 30):
    keyword_l = keyword.strip().lower()
    raw_items = []

    if isinstance(data, dict) and "results" in data:
        for m in data.get("results") or []:
            title = (m.get("title") or "").strip()
            tmdb_id = m.get("id")
            poster_path = m.get("poster_path")
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else None,
                }
            )
    elif isinstance(data, list):
        for m in data:
            tmdb_id = m.get("tmdb_id") or m.get("id")
            title = (m.get("title") or "").strip()
            poster_url = m.get("poster_url")
            if not poster_url and m.get("poster_path"):
                poster_url = f"{TMDB_IMG}{m['poster_path']}"
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {"tmdb_id": int(tmdb_id), "title": title, "poster_url": poster_url}
            )
    else:
        return []

    matched = [x for x in raw_items if keyword_l in x["title"].lower()]
    return (matched if matched else raw_items)[:limit]


def render_hero(data: dict | None, movie_id: int, tag: str):
    if not data:
        return
    backdrop = data.get("backdrop_url") or data.get("poster_url")
    title = html.escape(data.get("title") or "Untitled")
    overview = html.escape(data.get("overview") or "")
    bg = f'<img class="hero-bg" src="{html.escape(backdrop)}" alt=""/>' if backdrop else ""
    st.markdown(
        f'<div class="hero">{bg}'
        f'<div class="hero-content">'
        f'<div class="hero-tag">{html.escape(tag)}</div>'
        f'<div class="hero-title">{title}</div>'
        f'<div class="hero-overview">{overview}</div>'
        f'<a class="btn-primary" href="?view=details&amp;id={int(movie_id)}" target="_self">View details</a>'
        f"</div></div>",
        unsafe_allow_html=True,
    )


# =============================
# TOP NAV
# =============================
nav_brand, nav_tabs, nav_search = st.columns([1.3, 5.2, 2.5], gap="medium", vertical_alignment="center")

with nav_brand:
    st.markdown(
        '<a class="brand-link" href="?view=home" target="_self"><span class="brand">NextWatch</span></a>',
        unsafe_allow_html=True,
    )
with nav_tabs:
    on_details = st.session_state.view == "details"
    picked = st.radio(
        "Browse",
        NAV_ITEMS,
        format_func=lambda k: NAV_LABELS[k],
        horizontal=True,
        label_visibility="collapsed",
        # On a details page nothing is highlighted, so clicking any tab
        # (including Home) is a real change and takes you back to browsing.
        index=None if on_details else NAV_ITEMS.index(st.session_state.current_nav),
        key="nav_details" if on_details else "nav_home",
    )
with nav_search:
    typed = st.text_input(
        "Search",
        placeholder="Search movies, e.g. Inception",
        label_visibility="collapsed",
    ).strip()

if picked is not None:
    st.session_state.current_nav = picked
    if st.session_state.view == "details":
        go_home_state()
nav = st.session_state.current_nav

# ==========================================================
# SEARCH RESULTS (takes priority over any view)
# ==========================================================
if typed:
    if len(typed) < 2:
        st.markdown('<div class="msg">Type at least 2 characters to search.</div>', unsafe_allow_html=True)
    else:
        with st.spinner("Searching..."):
            data, err = api_get_json("/tmdb/search", params={"query": typed})
        if err or data is None:
            st.markdown(
                f'<div class="msg">Search failed. Check your connection and try again.<br><small>{html.escape(str(err))}</small></div>',
                unsafe_allow_html=True,
            )
        else:
            cards = parse_tmdb_search_to_cards(data, typed)
            if cards:
                render_grid(f"Results for “{typed}”", cards)
            else:
                st.markdown(
                    f'<div class="msg">No titles match “{html.escape(typed)}”. Try a different spelling or a shorter keyword.</div>',
                    unsafe_allow_html=True,
                )
    st.stop()

# ==========================================================
# VIEW: HOME
# ==========================================================
if st.session_state.view == "home":
    if nav == "home":
        with st.spinner("Loading your lineup..."):
            try:
                feeds, hero = load_home_bundle()
            except Exception:
                feeds, hero = {}, None

        if not feeds:
            st.markdown(
                '<div class="msg">Couldn’t load movies. The server may be waking up — refresh in a few seconds.</div>',
                unsafe_allow_html=True,
            )
            st.stop()

        if hero:
            render_hero(hero, hero["_id"], "#1 Trending today")

        for key, cards in feeds.items():
            render_rail(CATEGORY_LABELS[key], cards)
    else:
        with st.spinner("Loading movies..."):
            cards, err = api_get_json("/home", params={"category": nav, "limit": 30})
        if err or not cards:
            st.markdown(
                f'<div class="msg">Couldn’t load {html.escape(NAV_LABELS[nav])}. Refresh to try again.</div>',
                unsafe_allow_html=True,
            )
            st.stop()
        render_grid(NAV_LABELS[nav], cards)

# ==========================================================
# VIEW: DETAILS
# ==========================================================
elif st.session_state.view == "details":
    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.markdown(
            '<div class="msg">No movie selected.</div><a class="btn-ghost" href="?view=home" target="_self">Back to home</a>',
            unsafe_allow_html=True,
        )
        st.stop()

    with st.spinner("Loading details..."):
        data, err = api_get_json(f"/movie/id/{tmdb_id}")
    if err or not data:
        st.markdown(
            f'<div class="msg">Couldn’t load this movie.<br><small>{html.escape(str(err or "Unknown error"))}</small></div>'
            '<a class="btn-ghost" href="?view=home" target="_self">Back to home</a>',
            unsafe_allow_html=True,
        )
        st.stop()

    movie_title = data.get("title") or "Untitled"
    release = data.get("release_date") or "Unknown"
    genres_list = [g["name"] for g in data.get("genres", []) if g.get("name")]
    overview = data.get("overview") or "No overview available."
    backdrop = data.get("backdrop_url") or data.get("poster_url")
    poster = data.get("poster_url")

    bg_html = f'<img class="hero-bg" src="{html.escape(backdrop)}" alt=""/>' if backdrop else ""
    poster_html = (
        f'<div class="detail-poster"><img src="{html.escape(poster)}" alt="{html.escape(movie_title)}"/></div>'
        if poster
        else '<div class="detail-poster"><div class="no-poster"><span style="font-size:2rem;">🎬</span><span>No poster</span></div></div>'
    )
    chips = f'<span class="chip">{html.escape(release)}</span>' + "".join(
        f'<span class="chip chip-genre">{html.escape(g)}</span>' for g in genres_list
    )

    st.markdown(
        f'<div class="detail-hero">{bg_html}'
        f'<div class="detail-inner">{poster_html}'
        f'<div class="detail-info">'
        f'<div style="margin-bottom:1rem;"><a class="btn-ghost" href="?view=home" target="_self">← Back</a></div>'
        f'<div class="detail-title">{html.escape(movie_title)}</div>'
        f"<div>{chips}</div>"
        f'<div class="detail-overview">{html.escape(overview)}</div>'
        f"</div></div></div>",
        unsafe_allow_html=True,
    )

    title = movie_title.strip()
    if title:
        with st.spinner("Finding similar movies..."):
            bundle, err2 = api_get_json(
                "/movie/search",
                params={"query": title, "tfidf_top_n": 12, "genre_limit": 12},
            )

        tfidf_cards = []
        genre_cards = []
        if not err2 and bundle:
            tfidf_cards = to_cards_from_tfidf_items(bundle.get("tfidf_recommendations"))
            genre_cards = bundle.get("genre_recommendations") or []

        if not tfidf_cards and not genre_cards:
            genre_only, err3 = api_get_json(
                "/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18}
            )
            if not err3 and genre_only:
                genre_cards = genre_only

        if tfidf_cards:
            render_rail("More like this", tfidf_cards)
        if genre_cards:
            label = "Same genres" if tfidf_cards else "More like this"
            render_rail(label, genre_cards)
        if not tfidf_cards and not genre_cards:
            st.markdown(
                '<div class="msg">No recommendations available for this title yet.</div>',
                unsafe_allow_html=True,
            )