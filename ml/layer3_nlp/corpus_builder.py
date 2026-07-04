"""
PolicyPulse — Layer 3: Text Corpus Builder
Preprocessing, tokenization, and deduplication for the NLP pipeline.
"""

import re
import pandas as pd
from loguru import logger


# Common English stopwords relevant to filtering
CUSTOM_STOPWORDS = {
    "said", "also", "would", "could", "one", "two", "may", "new",
    "get", "like", "make", "many", "will", "can", "now", "just",
    "well", "even", "much", "per", "cent", "lakh", "crore",
}


def preprocess_text(text: str) -> str:
    """Clean and normalize text for NLP processing."""
    if not isinstance(text, str):
        return ""

    # Lowercase
    text = text.lower()

    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", "", text)

    # Remove special characters (keep alphanumeric, spaces, basic punctuation)
    text = re.sub(r"[^\w\s.,!?;:'-]", " ", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def tokenize(text: str) -> list[str]:
    """Simple whitespace tokenizer with stopword removal."""
    if not text:
        return []

    words = text.split()
    # Remove short words and stopwords
    words = [
        w for w in words
        if len(w) > 2 and w not in CUSTOM_STOPWORDS
    ]
    return words


def build_corpus(news_df: pd.DataFrame) -> pd.DataFrame:
    """Process raw news data into a clean corpus for topic modeling and sentiment."""
    logger.info(f"Building corpus from {len(news_df)} articles...")

    corpus = news_df.copy()

    # Combine title and content for richer text
    corpus["full_text"] = (
        corpus["title"].fillna("") + ". " + corpus["content"].fillna("")
    )

    # Preprocess
    corpus["clean_text"] = corpus["full_text"].apply(preprocess_text)
    corpus["tokens"] = corpus["clean_text"].apply(tokenize)
    corpus["token_count"] = corpus["tokens"].apply(len)

    # Filter out very short documents
    min_tokens = 5
    before = len(corpus)
    corpus = corpus[corpus["token_count"] >= min_tokens].reset_index(drop=True)
    logger.info(f"Filtered: {before} → {len(corpus)} articles (min {min_tokens} tokens)")

    # Deduplicate on clean text
    corpus = corpus.drop_duplicates(subset=["clean_text"]).reset_index(drop=True)
    logger.info(f"After dedup: {len(corpus)} articles")

    # Ensure date column
    if "published_date" in corpus.columns:
        corpus["published_date"] = pd.to_datetime(corpus["published_date"])
        corpus["week"] = corpus["published_date"].dt.isocalendar().week
        corpus["month"] = corpus["published_date"].dt.to_period("M").astype(str)

    return corpus


def get_topic_keywords() -> dict[str, list[str]]:
    """Domain-specific keyword lists for supervised topic labeling."""
    return {
        "wage_delays": [
            "wage", "payment", "delay", "pending", "backlog",
            "salary", "compensation", "transfer", "dblt", "account",
        ],
        "fund_adequacy": [
            "fund", "budget", "allocation", "crore", "funding",
            "expenditure", "fiscal", "demand", "supply", "shortfall",
        ],
        "tech_friction": [
            "biometric", "app", "aadhaar", "digital", "mobile",
            "connectivity", "satellite", "technology", "geo-tagged",
            "smartphone", "internet", "network",
        ],
        "policy_debate": [
            "policy", "parliament", "debate", "opposition", "government",
            "minister", "legislation", "reform", "act", "bill",
            "scheme", "program", "guarantee",
        ],
        "worker_rights": [
            "worker", "labour", "rights", "women", "participation",
            "scheduled", "caste", "tribe", "union", "protest",
            "demand", "guarantee", "employment",
        ],
    }
