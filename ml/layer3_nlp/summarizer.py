"""
PolicyPulse — Layer 3: Article Summarization
Extracts key concerns and generates concise summaries from the news corpus.
"""

import pandas as pd
from collections import Counter
from loguru import logger

from ml.layer3_nlp.corpus_builder import get_topic_keywords


def extract_key_concerns(corpus: pd.DataFrame, top_n: int = 10) -> list[dict]:
    """Extract the most frequently mentioned concerns from the corpus.
    
    Uses keyword frequency + sentiment weighting to identify the most
    salient and negatively-received concerns.
    """
    topic_keywords = get_topic_keywords()
    all_keywords = set()
    for keywords in topic_keywords.values():
        all_keywords.update(keywords)

    # Count keyword occurrences weighted by negative sentiment
    concern_scores = Counter()
    for _, row in corpus.iterrows():
        tokens = row.get("tokens", [])
        if not isinstance(tokens, list):
            continue

        sentiment = row.get("sentiment_score", 0)
        negativity_weight = max(-sentiment, 0.1)  # Weight by negativity

        for token in tokens:
            if token in all_keywords:
                concern_scores[token] += negativity_weight

    # Map concerns back to topics
    keyword_to_topic = {}
    for topic, keywords in topic_keywords.items():
        for kw in keywords:
            keyword_to_topic[kw] = topic

    top_concerns = []
    for keyword, score in concern_scores.most_common(top_n):
        topic = keyword_to_topic.get(keyword, "general")
        top_concerns.append({
            "concern": keyword,
            "topic": topic,
            "salience_score": round(score, 3),
            "mention_count": sum(
                1 for _, row in corpus.iterrows()
                if isinstance(row.get("tokens"), list) and keyword in row["tokens"]
            ),
        })

    logger.info(f"Extracted {len(top_concerns)} key concerns")
    return top_concerns


def generate_executive_summary(corpus: pd.DataFrame, concerns: list[dict]) -> str:
    """Generate a text executive summary of NLP findings.
    
    This is a template-based summary. In production, this could be replaced
    with an LLM API call for richer, more natural summaries.
    """
    total_articles = len(corpus)

    # Sentiment breakdown
    if "sentiment_label" in corpus.columns:
        sentiment_dist = corpus["sentiment_label"].value_counts()
        pos_pct = round(sentiment_dist.get("positive", 0) / total_articles * 100, 1)
        neg_pct = round(sentiment_dist.get("negative", 0) / total_articles * 100, 1)
        neu_pct = round(sentiment_dist.get("neutral", 0) / total_articles * 100, 1)
    else:
        pos_pct = neg_pct = neu_pct = 33.3

    # Topic breakdown
    if "predicted_topic" in corpus.columns:
        topic_dist = corpus["predicted_topic"].value_counts()
        top_topic = topic_dist.index[0]
        top_topic_pct = round(topic_dist.iloc[0] / total_articles * 100, 1)
    else:
        top_topic = "policy_debate"
        top_topic_pct = 25.0

    # Top concerns
    top_3_concerns = [c["concern"] for c in concerns[:3]]

    summary = f"""## NLP Sentiment & Topic Analysis — Executive Summary

**Corpus:** {total_articles} articles analysed from {corpus['published_date'].min().strftime('%B %Y') if 'published_date' in corpus.columns else 'N/A'} to {corpus['published_date'].max().strftime('%B %Y') if 'published_date' in corpus.columns else 'N/A'}.

**Sentiment:** Coverage of the MGNREGA → VB-G RAM G transition is predominantly {'negative' if neg_pct > pos_pct else 'positive' if pos_pct > neg_pct else 'neutral'}, with {neg_pct}% negative, {pos_pct}% positive, and {neu_pct}% neutral articles. The overall tone reflects {'concern about implementation challenges' if neg_pct > 40 else 'cautious optimism mixed with implementation concerns' if neg_pct > 25 else 'broadly positive reception'}.

**Dominant Topic:** *{top_topic.replace('_', ' ').title()}* accounts for {top_topic_pct}% of coverage, followed by {topic_dist.index[1].replace('_', ' ').title() if len(topic_dist) > 1 else 'N/A'} ({round(topic_dist.iloc[1] / total_articles * 100, 1) if len(topic_dist) > 1 else 0}%).

**Top Concerns:** The most salient issues identified are **{', '.join(top_3_concerns)}**. These concerns are weighted by both frequency of mention and the negativity of surrounding sentiment.

**Key Finding:** {_generate_key_finding(corpus, concerns)}

---
*Note: This analysis covers English-language national media coverage only. Regional-language coverage may present different sentiment patterns and is recommended as a stretch extension.*
"""
    return summary


def _generate_key_finding(corpus: pd.DataFrame, concerns: list[dict]) -> str:
    """Generate a data-driven key finding."""
    if not concerns:
        return "Insufficient data to generate a key finding."

    top_concern = concerns[0]

    if top_concern["topic"] == "wage_delays":
        return (
            "Wage payment delays remain the single most discussed concern, "
            "suggesting that the payment infrastructure migration from MGNREGA to "
            "VB-G RAM G's digital payment system is a critical bottleneck."
        )
    elif top_concern["topic"] == "fund_adequacy":
        return (
            "Fund adequacy under the new normative formula is the primary public concern, "
            "with states that historically drew more under the demand-driven model "
            "expressing worry about reduced allocations."
        )
    elif top_concern["topic"] == "tech_friction":
        return (
            "Technology friction — particularly around biometric attendance apps and "
            "rural connectivity — dominates public discussion, indicating that the "
            "digital-first approach of VB-G RAM G faces ground-level adoption challenges."
        )
    elif top_concern["topic"] == "policy_debate":
        return (
            "The transition is primarily discussed in policy terms, with debate centring "
            "on whether the normative funding model adequately accounts for regional "
            "variation in employment demand."
        )
    else:
        return (
            "Worker rights and participation equity are the dominant concern, "
            "with particular focus on ensuring that women and SC/ST workers "
            "do not lose ground during the scheme transition."
        )
