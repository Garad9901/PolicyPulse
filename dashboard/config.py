"""
PolicyPulse — Dashboard Configuration
"""

from pathlib import Path

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"
ASSETS_DIR = Path(__file__).parent / "assets"

# Dashboard settings
PAGE_TITLE = "PolicyPulse — MGNREGA Analytics"
PAGE_ICON = "📊"
LAYOUT = "wide"

# Color palette
COLORS = {
    "primary": "#3B82F6",
    "secondary": "#6366F1",
    "accent": "#14B8A6",
    "warning": "#F59E0B",
    "danger": "#F43F5E",
    "success": "#10B981",
    "bg_primary": "#0F172A",
    "bg_secondary": "#1E293B",
    "text_primary": "#F1F5F9",
    "text_secondary": "#94A3B8",
}
