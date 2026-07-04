"""
PolicyPulse — Page 5: Policy Brief
Auto-rendered policy brief for policymakers.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.database import get_panel_data, get_risk_predictions, get_news_corpus, get_transition_data

st.set_page_config(page_title="PolicyPulse — Policy Brief", page_icon="📋", layout="wide")

css_path = Path(__file__).parent.parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{open(css_path).read()}</style>", unsafe_allow_html=True)

st.markdown("""
<h1 style="font-size: 2rem; font-weight: 800; color: #F1F5F9;">
    📋 Policy Brief
</h1>
<p style="color: #94A3B8;">Auto-generated summary for policymakers and stakeholders</p>
""", unsafe_allow_html=True)

st.markdown("---")

panel = get_panel_data()
risk = get_risk_predictions()
corpus = get_news_corpus()
transition = get_transition_data()

# --- Load policy brief markdown ---
docs_path = Path(__file__).parent.parent.parent / "docs" / "policy_brief.md"

if docs_path.exists():
    with open(docs_path) as f:
        brief_content = f.read()
    st.markdown(brief_content)
else:
    # Auto-generate from data
    st.markdown("""
    <div style="
        max-width: 800px; 
        margin: 0 auto; 
        background: rgba(30, 41, 59, 0.6);
        padding: 2.5rem;
        border-radius: 16px;
        border: 1px solid rgba(148, 163, 184, 0.1);
    ">
    """, unsafe_allow_html=True)

    st.markdown("# MGNREGA → VB-G RAM G: Transition Assessment Brief")
    st.markdown("*PolicyPulse Analytics Platform — Auto-Generated Summary*")
    st.markdown("---")

    # Section 1: Context
    st.markdown("## 1. Context")
    st.markdown("""
    In December 2025, the Government of India replaced the Mahatma Gandhi National Rural 
    Employment Guarantee Act (MGNREGA) with the **Viksit Bharat – Guarantee for Rozgar 
    aur Ajeevika Mission (Gramin)** (VB-G RAM G). This brief summarises key findings from 
    an independent analytical review of a decade of MGNREGA data and the ongoing transition.
    """)

    # Section 2: Key Findings
    st.markdown("## 2. Key Findings")

    if not panel.empty:
        total_expenditure = panel["total_wages_paid"].sum()
        total_assets = int(panel["total_works_completed"].sum())
        avg_util = panel["fund_utilization_pct"].mean()
        avg_women = panel["women_persondays_pct"].mean()

        st.markdown(f"""
        **Historical Performance (2014–2025):**
        - Total wages disbursed: **₹{total_expenditure/100:.0f} thousand crore**
        - Rural assets completed: **{total_assets:,}**
        - Average fund utilization: **{avg_util:.1f}%**
        - Average women's participation: **{avg_women:.1f}%**
        """)

    if not risk.empty:
        risk_counts = risk["risk_category"].value_counts()
        high_risk = risk_counts.get("High", 0)
        total = len(risk)

        st.markdown(f"""
        **Transition Risk Assessment:**
        - **{high_risk}** districts ({high_risk/total*100:.1f}%) classified as **high risk** for transition friction
        - Primary risk drivers: funding formula mismatch, low state capacity, demand volatility
        - States with the highest proportion of high-risk districts require targeted support
        """)

    if not corpus.empty:
        avg_sent = corpus["sentiment_score"].mean()
        neg_pct = (corpus["sentiment_label"] == "negative").mean() * 100

        st.markdown(f"""
        **Public Sentiment (NLP Analysis):**
        - **{len(corpus)}** news articles analysed
        - Average sentiment score: **{avg_sent:.3f}** (scale: -1.0 to +1.0)
        - **{neg_pct:.1f}%** of coverage carries negative sentiment
        - Top concerns: wage delays, fund adequacy, technology friction
        """)

    # Section 3: Recommendations
    st.markdown("## 3. Recommendations")
    st.markdown("""
    1. **Prioritise high-risk districts** for additional administrative support and funding buffers 
       during the transition period
    2. **Address technology friction** by ensuring robust connectivity and training before mandating 
       biometric attendance in remote blocks
    3. **Monitor wage payment timelines** closely — delays are the single most cited concern in 
       public discourse and have historically correlated with lower scheme participation
    4. **Consider a hybrid funding formula** that blends normative allocation with a demand-responsive 
       buffer for drought-prone and high-demand districts
    5. **Maintain transparency** by keeping the legacy MGNREGA data portal accessible even after 
       full migration to the new system
    """)

    # Section 4: Methodology
    st.markdown("## 4. Methodology Note")
    st.markdown("""
    This analysis is based on synthetic data calibrated to publicly available MGNREGA statistics. 
    The transition risk model uses a LightGBM gradient-boosted classifier with features derived 
    from historical funding patterns, state capacity indicators, and demographic participation 
    shares. NLP analysis uses keyword-based topic classification and rule-based sentiment scoring.
    
    **All findings are framed as associative, not causal.** The rainfall–employment correlation, 
    for example, is consistent with the scheme functioning as an informal drought safety net, but 
    does not prove causation.
    """)

    st.markdown("</div>", unsafe_allow_html=True)

    # Export hint
    st.markdown("---")
    st.info("💡 **Tip:** Use Ctrl+P to print this page as a PDF for sharing with stakeholders.")
