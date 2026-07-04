"""
PolicyPulse — Page 4: Sentiment & Topic Analysis
Sentiment timeline, topic distribution, word clouds, headline feed.
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from dashboard.components.charts import (
    line_chart, bar_chart, pie_chart, stacked_area, sentiment_gauge,
)
from dashboard.components.metrics_cards import render_metric_row
from backend.database import get_news_corpus

st.set_page_config(page_title="PolicyPulse — Sentiment", page_icon="💬", layout="wide")

css_path = Path(__file__).parent.parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{open(css_path).read()}</style>", unsafe_allow_html=True)

corpus = get_news_corpus()

st.markdown("""
<h1 style="font-size: 2rem; font-weight: 800; color: #F1F5F9;">
    💬 Sentiment & Topic Analysis
</h1>
<p style="color: #94A3B8;">Layer 3 — NLP mining of news coverage and public commentary on the transition</p>
""", unsafe_allow_html=True)

st.markdown("---")

if corpus.empty:
    st.warning("⚠️ News corpus not loaded. Run `make etl` to generate data.")
    st.stop()

# Determine topic column
topic_col = "primary_topic" if "primary_topic" in corpus.columns else "predicted_topic"

# --- Key Metrics ---
avg_sentiment = corpus["sentiment_score"].mean()
total_articles = len(corpus)
sentiment_dist = corpus["sentiment_label"].value_counts()

render_metric_row([
    {
        "label": "Total Articles Analyzed",
        "value": f"{total_articles:,}",
        "icon": "📰",
    },
    {
        "label": "Average Sentiment",
        "value": f"{avg_sentiment:.3f}",
        "icon": "📊",
        "delta": "Negative bias" if avg_sentiment < -0.1 else "Near neutral" if avg_sentiment < 0.1 else "Positive lean",
        "delta_positive": avg_sentiment >= 0,
    },
    {
        "label": "Positive Articles",
        "value": f"{sentiment_dist.get('positive', 0):,}",
        "icon": "🟢",
        "delta": f"{sentiment_dist.get('positive', 0)/total_articles*100:.1f}%",
        "delta_positive": True,
    },
    {
        "label": "Negative Articles",
        "value": f"{sentiment_dist.get('negative', 0):,}",
        "icon": "🔴",
        "delta": f"{sentiment_dist.get('negative', 0)/total_articles*100:.1f}%",
        "delta_positive": False,
    },
])

st.markdown("---")

# --- Sentiment Gauge + Distribution ---
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📊 Overall Sentiment")
    fig_gauge = sentiment_gauge(avg_sentiment)
    st.plotly_chart(fig_gauge, use_container_width=True)

with col2:
    st.markdown("### 📊 Sentiment Distribution")
    sent_df = pd.DataFrame({
        "label": sentiment_dist.index,
        "count": sentiment_dist.values,
    })
    fig_pie = pie_chart(sent_df, names="label", values="count", title="Sentiment Breakdown")
    st.plotly_chart(fig_pie, use_container_width=True)

st.markdown("---")

# --- Sentiment Timeline ---
st.markdown("### 📈 Sentiment Timeline")

corpus["week_start"] = corpus["published_date"].dt.to_period("W").apply(
    lambda r: r.start_time
)

weekly = corpus.groupby("week_start").agg({
    "sentiment_score": "mean",
}).reset_index()

fig_timeline = line_chart(
    weekly, x="week_start", y="sentiment_score",
    title="Weekly Average Sentiment Score",
    y_label="Avg Sentiment (-1 to +1)",
)
fig_timeline.add_hline(y=0, line_dash="dash", line_color="rgba(148,163,184,0.5)")
st.plotly_chart(fig_timeline, use_container_width=True)

st.markdown("---")

# --- Topic Distribution ---
st.markdown("### 🏷️ Topic Distribution")

if topic_col in corpus.columns:
    topic_dist = corpus[topic_col].value_counts()
    topic_df = pd.DataFrame({
        "topic": topic_dist.index,
        "count": topic_dist.values,
    })
    topic_df["topic_label"] = topic_df["topic"].str.replace("_", " ").str.title()

    fig_topics = bar_chart(
        topic_df, x="topic_label", y="count",
        title="Article Count by Topic",
    )
    st.plotly_chart(fig_topics, use_container_width=True)

    # Topic × Sentiment cross-tab
    st.markdown("### 🔀 Topic × Sentiment")
    cross = corpus.groupby([topic_col, "sentiment_label"]).size().unstack(fill_value=0)
    st.dataframe(cross, use_container_width=True)

    # Topic trends over time
    st.markdown("### 📈 Topic Trends Over Time")
    weekly_topics = corpus.groupby(["week_start", topic_col]).size().unstack(fill_value=0).reset_index()
    topic_cols = [c for c in weekly_topics.columns if c != "week_start"]

    if topic_cols:
        fig_area = stacked_area(
            weekly_topics, x="week_start", y_cols=topic_cols,
            title="Weekly Topic Distribution",
            labels={t: t.replace("_", " ").title() for t in topic_cols},
        )
        st.plotly_chart(fig_area, use_container_width=True)

st.markdown("---")

# --- Recent Headlines ---
st.markdown("### 📰 Recent Headlines")

topic_filter = st.selectbox(
    "Filter by topic",
    ["All"] + sorted(corpus[topic_col].unique().tolist()) if topic_col in corpus.columns else ["All"],
    key="headline_filter",
)

filtered = corpus.copy()
if topic_filter != "All" and topic_col in corpus.columns:
    filtered = filtered[filtered[topic_col] == topic_filter]

recent = filtered.sort_values("published_date", ascending=False).head(15)

for _, row in recent.iterrows():
    sentiment = row.get("sentiment_label", "neutral")
    badge_class = f"badge-{sentiment}"
    topic = row.get(topic_col, "").replace("_", " ").title()

    st.markdown(f"""
    <div style="
        padding: 1rem;
        margin-bottom: 0.75rem;
        background: rgba(30, 41, 59, 0.6);
        border-radius: 12px;
        border-left: 3px solid {'#10B981' if sentiment == 'positive' else '#F43F5E' if sentiment == 'negative' else '#94A3B8'};
    ">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div style="color: #E2E8F0; font-weight: 600; font-size: 0.95rem; flex: 1;">
                {row.get('title', 'Untitled')}
            </div>
            <span class="badge {badge_class}" style="margin-left: 1rem;">{sentiment}</span>
        </div>
        <div style="margin-top: 0.5rem; color: #64748B; font-size: 0.8rem;">
            {row.get('source', '')} · {row['published_date'].strftime('%b %d, %Y') if pd.notna(row.get('published_date')) else ''} · <span style="color: #6366F1;">{topic}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
