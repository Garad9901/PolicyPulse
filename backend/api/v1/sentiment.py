"""
PolicyPulse — Layer 3 API: NLP Sentiment & Topic Endpoints
"""

from fastapi import APIRouter, Query
from typing import Optional
from backend.database import get_news_corpus

router = APIRouter()


@router.get("/topics")
async def get_topics():
    """Get topic distribution across the corpus."""
    corpus = get_news_corpus()
    if corpus.empty:
        return {"error": "News corpus not loaded"}

    if "primary_topic" in corpus.columns:
        topic_col = "primary_topic"
    elif "predicted_topic" in corpus.columns:
        topic_col = "predicted_topic"
    else:
        return {"error": "No topic labels in corpus"}

    distribution = corpus[topic_col].value_counts().to_dict()
    return {
        "total_articles": len(corpus),
        "distribution": distribution,
    }


@router.get("/timeline")
async def get_sentiment_timeline():
    """Get weekly sentiment trend line."""
    corpus = get_news_corpus()
    if corpus.empty:
        return {"error": "News corpus not loaded"}

    corpus["week_start"] = corpus["published_date"].dt.to_period("W").apply(
        lambda r: r.start_time
    )

    weekly = corpus.groupby("week_start").agg({
        "sentiment_score": ["mean", "count"],
    }).reset_index()

    weekly.columns = ["week_start", "avg_sentiment", "article_count"]
    weekly["week_start"] = weekly["week_start"].astype(str)

    return {"data": weekly.to_dict("records")}


@router.get("/concerns")
async def get_top_concerns(
    top_n: int = Query(10),
):
    """Get top recurring concerns from the corpus."""
    corpus = get_news_corpus()
    if corpus.empty:
        return {"error": "News corpus not loaded"}

    # Simple keyword frequency as proxy
    if "primary_topic" in corpus.columns:
        topic_sentiment = corpus.groupby("primary_topic").agg({
            "sentiment_score": "mean",
        }).reset_index()
        topic_sentiment.columns = ["topic", "avg_sentiment"]
        topic_sentiment = topic_sentiment.sort_values("avg_sentiment")

        return {
            "concerns": topic_sentiment.to_dict("records"),
        }

    return {"concerns": []}


@router.get("/recent-headlines")
async def get_recent_headlines(
    n: int = Query(20),
    topic: Optional[str] = Query(None),
):
    """Get most recent headlines with sentiment labels."""
    corpus = get_news_corpus()
    if corpus.empty:
        return {"error": "News corpus not loaded"}

    if topic and "primary_topic" in corpus.columns:
        corpus = corpus[corpus["primary_topic"] == topic]

    recent = corpus.sort_values("published_date", ascending=False).head(n)

    return {
        "headlines": recent[[
            "title", "source", "published_date", "sentiment_label",
            "sentiment_score", "primary_topic",
        ]].to_dict("records"),
    }
