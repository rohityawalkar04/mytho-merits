"""Selectable mythology categories backed by the curated episode library."""
from src.source_library import CATEGORIES, CATEGORY_EPISODES, category_label, episodes_for_category

# Kept for callers that want to inspect which episode IDs belong to a category.
ENABLED_EPISODES = CATEGORY_EPISODES
