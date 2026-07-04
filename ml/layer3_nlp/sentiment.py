"""
PolicyPulse — Layer 3: Sentiment Analysis
Transformer-based sentiment scoring with time-series aggregation.
"""

import pandas as pd
import numpy as np
from loguru import logger


def rule_based_sentiment(text: str) -> float:
    """Rule-based sentiment scorer as a lightweight fallback.
    
    Uses keyword matching with polarity weights.
    Returns: float in [-1.0, 1.0]
    """
    if not isinstance(text, str):
        return 0.0

    text_lower = text.lower()

    positive_words = {
        "welcome": 0.3, "positive": 0.3, "progress": 0.3, "improve": 0.3,
        "success": 0.4, "benefit": 0.3, "increase": 0.2, "growth": 0.2,
        "efficient": 0.3, "effective": 0.3, "modernise": 0.2, "transform": 0.2,
        "achievement": 0.3, "milestone": 0.3, "support": 0.2, "empower": 0.3,
        "guarantee": 0.2, "expand": 0.2, "strengthen": 0.3,
    }

    negative_words = {
        "delay": -0.3, "protest": -0.4, "failure": -0.4, "decline": -0.3,
        "crisis": -0.4, "corrupt": -0.5, "problem": -0.3, "issue": -0.2,
        "concern": -0.2, "struggle": -0.3, "deficit": -0.3, "shortage": -0.3,
        "backlog": -0.3, "pending": -0.2, "crash": -0.4, "exclusion": -0.4,
        "cut": -0.3, "slash": -0.3, "inadequate": -0.4, "reject": -0.3,
        "criticise": -0.3, "oppose": -0.3, "demand": -0.1, "lack": -0.3,
    }

    score = 0.0
    word_count = 0

    for word, weight in positive_words.items():
        if word in text_lower:
            score += weight
            word_count += 1

    for word, weight in negative_words.items():
        if word in text_lower:
            score += weight  # weight is already negative
            word_count += 1

    # Normalize by number of matched words (avoid amplification)
    if word_count > 0:
        score = score / (word_count ** 0.5)

    return max(min(score, 1.0), -1.0)


def score_sentiment(corpus: pd.DataFrame, method: str = "rule_based") -> pd.DataFrame:
    """Score sentiment for all articles in the corpus.
    
    Methods:
    - 'rule_based': Fast keyword-based scoring (default, no dependencies)
    - 'transformer': Uses a pre-trained sentiment model (requires transformers)
    """
    logger.info(f"Scoring sentiment using {method} method...")

    if method == "transformer":
        try:
            return _transformer_sentiment(corpus)
        except ImportError:
            logger.warning("Transformers not available — falling back to rule-based")
            method = "rule_based"

    if method == "rule_based":
        corpus = corpus.copy()
        text_col = "clean_text" if "clean_text" in corpus.columns else "content"

        corpus["sentiment_score"] = corpus[text_col].apply(rule_based_sentiment)
        corpus["sentiment_label"] = corpus["sentiment_score"].apply(
            lambda x: "positive" if x > 0.15
            else "negative" if x < -0.15
            else "neutral"
        )

    logger.info(f"Sentiment distribution:\n{corpus['sentiment_label'].value_counts()}")
    return corpus


def _transformer_sentiment(corpus: pd.DataFrame) -> pd.DataFrame:
    """Use a Hugging Face transformer for sentiment scoring."""
    from transformers import pipeline

    classifier = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
        truncation=True,
        max_length=512,
    )

    corpus = corpus.copy()
    text_col = "clean_text" if "clean_text" in corpus.columns else "content"

    results = classifier(corpus[text_col].tolist(), batch_size=32)

    corpus["sentiment_label"] = [r["label"].lower() for r in results]
    corpus["sentiment_score"] = [
        r["score"] if r["label"] == "POSITIVE" else -r["score"]
        for r in results
    ]

    return corpus


def compute_sentiment_timeline(corpus: pd.DataFrame) -> pd.DataFrame:
    """Aggregate sentiment by week for time-series visualization."""
    if "published_date" not in corpus.columns:
        return pd.DataFrame()

    corpus = corpus.copy()
    corpus["published_date"] = pd.to_datetime(corpus["published_date"])
    corpus["week_start"] = corpus["published_date"].dt.to_period("W").apply(
        lambda r: r.start_time
    )

    weekly = corpus.groupby("week_start").agg({
        "sentiment_score": ["mean", "std", "count"],
        "sentiment_label": lambda x: (x == "positive").sum(),
    }).reset_index()

    weekly.columns = [
        "week_start", "avg_sentiment", "sentiment_std",
        "article_count", "positive_count",
    ]

    weekly["negative_count"] = (
        corpus.groupby("week_start")["sentiment_label"]
        .apply(lambda x: (x == "negative").sum())
        .values
    )

    weekly["neutral_count"] = (
        weekly["article_count"] - weekly["positive_count"] - weekly["negative_count"]
    )

    weekly["positivity_ratio"] = (
        weekly["positive_count"] / weekly["article_count"]
    ).round(4)

    logger.info(f"Sentiment timeline: {len(weekly)} weeks")
    return weekly


def sentiment_by_topic(corpus: pd.DataFrame) -> pd.DataFrame:
    """Cross-tabulate sentiment by topic."""
    if "predicted_topic" not in corpus.columns:
        return pd.DataFrame()

    cross_tab = corpus.groupby(["predicted_topic", "sentiment_label"]).size()
    cross_tab = cross_tab.unstack(fill_value=0).reset_index()

    # Add average sentiment per topic
    avg_sentiment = corpus.groupby("predicted_topic")["sentiment_score"].mean()
    cross_tab = cross_tab.merge(
        avg_sentiment.reset_index().rename(columns={"sentiment_score": "avg_sentiment"}),
        on="predicted_topic",
    )

    return cross_tab
