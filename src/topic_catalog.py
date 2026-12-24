"""Selectable mythology categories and currently reviewed episode coverage.

The menu is intentionally broader than the enabled source library. A category is
not generation-enabled until its source dossier has been curated in
src/scriptural_validator.py. This prevents a dropdown choice from implying
scriptural validation that the project cannot yet perform.
"""

CATEGORIES = [
    ("ganesha", "श्री गणेश"),
    ("mahadev", "महादेव"),
    ("krishna", "श्रीकृष्ण"),
    ("rama", "श्रीराम"),
    ("hanuman", "हनुमान जी"),
    ("parvati", "माता पार्वती"),
    ("durga", "माता दुर्गा"),
    ("lakshmi", "माता लक्ष्मी"),
    ("saraswati", "माता सरस्वती"),
    ("kartikeya", "कार्तिकेय"),
    ("vishnu", "विष्णु भगवान"),
    ("narasimha", "नृसिंह भगवान"),
    ("surya", "सूर्य देव"),
    ("krishna_bala", "श्रीकृष्ण बाललीला"),
    ("shiva_parvati", "शिव-पार्वती कथाएँ"),
    ("ramayana", "रामायण"),
    ("mahabharata", "महाभारत"),
    ("bhagavad_gita", "भगवद्गीता"),
    ("shiva_purana", "शिव पुराण"),
    ("vishnu_purana", "विष्णु पुराण"),
    ("bhagavata_purana", "भागवत पुराण"),
    ("garuda_purana", "गरुड़ पुराण"),
    ("devi_bhagavata", "देवी भागवत"),
    ("samudra_manthan", "समुद्र मंथन"),
    ("devotees", "भक्तों की कथाएँ"),
]

# Only these episodes currently have curated source dossiers and may generate.
# Expand this map only alongside reviewed primary-text references and anchors.
ENABLED_EPISODES = {
    "krishna": [
        "श्रीकृष्ण और सुदामा की मित्रता",
        "श्रीकृष्ण द्वारा गोवर्धन पर्वत उठाना",
    ],
}


def category_label(category_id: str) -> str:
    for key, label in CATEGORIES:
        if key == category_id:
            return label
    raise ValueError(f"Unknown mythology category: {category_id!r}")


def episodes_for_category(category_id: str) -> list[str]:
    category_label(category_id)  # Validate the category ID.
    episodes = ENABLED_EPISODES.get(category_id, [])
    if not episodes:
        raise ValueError(
            f"SOURCE_LIBRARY_NOT_READY: {category_label(category_id)} is visible "
            "in the selector, but has no curated scriptural source dossier yet. "
            "Generation is blocked until its source material is reviewed."
        )
    return episodes
