"""
PolicyPulse — News Corpus Ingestion Pipeline
Builds a synthetic news corpus about the MGNREGA → VB-G RAM G transition.

In production, this would pull from NewsAPI, Google News RSS, or parliamentary Q&A transcripts.
"""

import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from loguru import logger

from etl.utils import RAW_DIR, STATES, MAJOR_STATES, setup_logger


np.random.seed(42)
random.seed(42)


# --- Topic Templates ---
# Each topic has headlines, content snippets, and sentiment bias
TOPIC_TEMPLATES = {
    "wage_delays": {
        "headlines": [
            "MGNREGA workers in {state} await wages for over {n} days",
            "Wage payment delays persist in {state} amid scheme transition",
            "Workers protest delayed MGNREGA payments in {state}",
            "{state}: MGNREGA wage backlog crosses ₹{amount} crore",
            "Centre clears pending MGNREGA wages for {state} workers",
            "Digital payment glitches cause wage delays in rural {state}",
            "VB-G RAM G rollout: {state} workers report wage transfer issues",
        ],
        "sentiment_range": (-0.7, -0.2),
        "weight": 0.25,
    },
    "fund_adequacy": {
        "headlines": [
            "{state} flags funding gap under new VB-G RAM G formula",
            "Budget cut: MGNREGA allocation slashed to ₹{amount} crore",
            "States demand higher allocation under VB-G RAM G normative formula",
            "Centre's VB-G RAM G allocation at ₹95,700 crore — is it enough?",
            "Opposition criticises reduced MGNREGA funding in transition year",
            "{state} CM writes to Centre seeking additional VB-G RAM G funds",
            "Rural development ministry defends normative funding model",
        ],
        "sentiment_range": (-0.5, 0.1),
        "weight": 0.20,
    },
    "tech_friction": {
        "headlines": [
            "Biometric attendance app crashes in {state} gram panchayats",
            "Rural workers struggle with mandatory geo-tagged photo uploads",
            "Satellite-based asset mapping yet to cover {state} blocks",
            "VB-G RAM G mobile app: connectivity issues in remote {state} villages",
            "Aadhaar-linked attendance causing exclusion of elderly workers",
            "Digital divide: {state}'s rural areas lag in VB-G RAM G tech readiness",
            "{state} seeks extension for biometric infrastructure rollout",
        ],
        "sentiment_range": (-0.6, -0.1),
        "weight": 0.18,
    },
    "policy_debate": {
        "headlines": [
            "MGNREGA to VB-G RAM G: what changes for rural workers",
            "125-day guarantee: a step forward or rebranding exercise?",
            "Parliament debate: opposition questions VB-G RAM G transition",
            "Experts assess the normative vs demand-driven funding shift",
            "VB-G RAM G: Will the new scheme deliver on its promises?",
            "Rural development experts welcome expanded employment guarantee",
            "{state} economist: 'Normative formula could disadvantage drought-prone districts'",
            "Government: VB-G RAM G modernises India's rural safety net",
        ],
        "sentiment_range": (-0.3, 0.4),
        "weight": 0.22,
    },
    "worker_rights": {
        "headlines": [
            "Women workers demand equal wages under VB-G RAM G",
            "SC/ST participation in MGNREGA declines in {state}",
            "Trade unions demand guaranteed 150 days under new scheme",
            "MGNREGA ombudsman vacancies leave workers without recourse",
            "Child care facilities at MGNREGA worksites remain absent in {state}",
            "Workers' group: VB-G RAM G must retain demand-driven job guarantee",
            "{state} panchayat women lead campaign for VB-G RAM G awareness",
        ],
        "sentiment_range": (-0.5, 0.0),
        "weight": 0.15,
    },
}

# News sources
SOURCES = [
    "The Hindu", "The Indian Express", "NDTV", "Hindustan Times",
    "The Wire", "Scroll.in", "Down To Earth", "LiveMint",
    "Economic Times", "The Print", "India Today", "Business Standard",
    "Deccan Herald", "Tribune India", "The Telegraph", "Frontline",
]


def _generate_article(topic: str, templates: dict, publish_date: datetime) -> dict:
    """Generate a single synthetic news article."""
    state_code = random.choice(MAJOR_STATES)
    state_name = STATES[state_code]

    headline = random.choice(templates["headlines"]).format(
        state=state_name,
        n=random.randint(15, 90),
        amount=random.randint(500, 5000),
    )

    sentiment = np.random.uniform(*templates["sentiment_range"])

    # Generate realistic article content
    content_parts = [
        f"{headline}.",
        f"In {state_name}, the transition from MGNREGA to VB-G RAM G has raised concerns.",
        f"Local officials report that {random.randint(30, 80)}% of workers have been enrolled.",
        f"The state government has allocated ₹{random.randint(100, 2000)} crore for the transition.",
        f"Worker representatives have {random.choice(['welcomed', 'criticised', 'cautiously assessed'])} the changes.",
    ]

    return {
        "title": headline,
        "source": random.choice(SOURCES),
        "published_date": publish_date.strftime("%Y-%m-%d"),
        "content": " ".join(content_parts),
        "url": f"https://example.com/article/{publish_date.strftime('%Y%m%d')}/{random.randint(1000, 9999)}",
        "language": "en",
        "primary_topic": topic,
        "sentiment_score": round(sentiment, 3),
        "sentiment_label": (
            "positive" if sentiment > 0.15
            else "negative" if sentiment < -0.15
            else "neutral"
        ),
    }


def generate_news_corpus(
    start_date: str = "2025-06-01",
    end_date: str = "2026-06-30",
    articles_per_week: int = 12,
) -> pd.DataFrame:
    """Generate synthetic news corpus covering the transition period."""
    logger.info(f"Generating news corpus from {start_date} to {end_date}...")

    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    n_weeks = int((end - start).days / 7)

    all_articles = []
    topics = list(TOPIC_TEMPLATES.keys())
    weights = [TOPIC_TEMPLATES[t]["weight"] for t in topics]

    for week in range(n_weeks):
        week_start = start + timedelta(weeks=week)

        # Vary articles per week (more during transition ramp-up)
        if week < 12:
            n_articles = articles_per_week // 2  # Pre-transition: fewer
        elif week < 30:
            n_articles = articles_per_week       # Active transition: peak
        else:
            n_articles = int(articles_per_week * 0.7)  # Post-initial rollout: settling

        for _ in range(n_articles):
            topic = random.choices(topics, weights=weights, k=1)[0]
            publish_date = week_start + timedelta(days=random.randint(0, 6))
            article = _generate_article(topic, TOPIC_TEMPLATES[topic], publish_date)
            all_articles.append(article)

    df = pd.DataFrame(all_articles)
    df["published_date"] = pd.to_datetime(df["published_date"])
    df = df.sort_values("published_date").reset_index(drop=True)

    logger.info(f"Generated {len(df)} articles across {n_weeks} weeks")
    return df


def save_raw_data(df: pd.DataFrame):
    """Save news corpus to CSV."""
    output_path = RAW_DIR / "news_corpus.csv"
    df.to_csv(output_path, index=False)
    logger.info(f"Saved news corpus to {output_path}")


if __name__ == "__main__":
    setup_logger("ingest_news")
    df = generate_news_corpus()
    save_raw_data(df)
    print(f"\n[SUCCESS] Generated {len(df)} articles")
    print(f"   Topics: {df['primary_topic'].value_counts().to_dict()}")
    print(f"   Sentiment: {df['sentiment_label'].value_counts().to_dict()}")
    print(f"   Date range: {df['published_date'].min()} to {df['published_date'].max()}")
