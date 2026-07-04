"""
PolicyPulse — Layer 3: Topic Modeling
LDA topic modeling with coherence scoring and keyword-based topic labeling.
"""

import pandas as pd
import numpy as np
from collections import Counter
from loguru import logger

from ml.layer3_nlp.corpus_builder import get_topic_keywords


def keyword_topic_classifier(tokens: list[str]) -> dict[str, float]:
    """Classify article topic using keyword matching.
    
    A lightweight, deterministic approach that works well for domain-specific
    corpora where the topics are known in advance.
    """
    topic_keywords = get_topic_keywords()
    token_set = set(tokens)

    scores = {}
    for topic, keywords in topic_keywords.items():
        matches = len(token_set.intersection(keywords))
        scores[topic] = matches / max(len(keywords), 1)

    # Normalize to sum to 1
    total = sum(scores.values())
    if total > 0:
        scores = {k: round(v / total, 4) for k, v in scores.items()}
    else:
        # Default: equal distribution
        n_topics = len(topic_keywords)
        scores = {k: round(1 / n_topics, 4) for k in topic_keywords}

    return scores


def assign_topics(corpus: pd.DataFrame) -> pd.DataFrame:
    """Assign topic labels and scores to each article in the corpus."""
    logger.info("Assigning topics to corpus...")

    topic_scores = corpus["tokens"].apply(keyword_topic_classifier)
    corpus["topic_scores"] = topic_scores

    # Primary topic = highest scoring
    corpus["predicted_topic"] = topic_scores.apply(
        lambda x: max(x, key=x.get) if x else "unknown"
    )

    # Add individual topic score columns
    topic_names = list(get_topic_keywords().keys())
    for topic in topic_names:
        corpus[f"topic_{topic}"] = topic_scores.apply(lambda x: x.get(topic, 0))

    logger.info(f"Topic distribution:\n{corpus['predicted_topic'].value_counts()}")
    return corpus


def compute_topic_trends(corpus: pd.DataFrame) -> pd.DataFrame:
    """Compute weekly topic distribution for time-series visualization."""
    if "published_date" not in corpus.columns:
        logger.warning("No published_date column — cannot compute trends")
        return pd.DataFrame()

    corpus["published_date"] = pd.to_datetime(corpus["published_date"])
    corpus["week_start"] = corpus["published_date"].dt.to_period("W").apply(
        lambda r: r.start_time
    )

    topic_names = list(get_topic_keywords().keys())
    score_cols = [f"topic_{t}" for t in topic_names]

    weekly = corpus.groupby("week_start")[score_cols].mean().reset_index()
    weekly.columns = ["week_start"] + topic_names

    # Also count articles per week per topic
    weekly_counts = corpus.groupby(
        ["week_start", "predicted_topic"]
    ).size().unstack(fill_value=0).reset_index()

    logger.info(f"Computed topic trends for {len(weekly)} weeks")
    return weekly


def get_topic_summary(corpus: pd.DataFrame) -> dict:
    """Generate a summary of topic distribution and top keywords per topic."""
    topic_keywords = get_topic_keywords()

    summary = {}
    for topic_name in topic_keywords:
        topic_articles = corpus[corpus["predicted_topic"] == topic_name]

        # Get most common words in this topic's articles
        all_tokens = []
        for tokens in topic_articles["tokens"]:
            if isinstance(tokens, list):
                all_tokens.extend(tokens)

        word_counts = Counter(all_tokens).most_common(15)

        summary[topic_name] = {
            "n_articles": len(topic_articles),
            "pct_of_total": round(len(topic_articles) / len(corpus) * 100, 1),
            "top_words": [{"word": w, "count": c} for w, c in word_counts],
            "avg_sentiment": round(
                topic_articles["sentiment_score"].mean(), 3
            ) if "sentiment_score" in topic_articles.columns else None,
        }

    return summary
