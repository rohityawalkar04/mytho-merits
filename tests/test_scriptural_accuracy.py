import pytest

from src.scriptural_validator import get_source_dossier


def test_sudama_topic_resolves_to_bhagavata_source_dossier():
    dossier = get_source_dossier("श्रीकृष्ण और सुदामा की मित्रता")
    assert dossier["tradition"] == "Bhagavata Purana, Tenth Canto, chapters 10.80–10.81"
    assert any("four handfuls of flattened rice" in item["supports"]
               for item in dossier["references"])


def test_govardhan_topic_resolves_to_bhagavata_source_dossier():
    dossier = get_source_dossier("श्रीकृष्ण द्वारा गोवर्धन पर्वत उठाना")
    assert "10.25" in dossier["tradition"]


def test_unknown_topic_fails_closed_before_generation():
    with pytest.raises(ValueError, match="SCRIPTURAL_SOURCE_NOT_CONFIGURED"):
        get_source_dossier("कर्ण और अर्जुन का अंतिम युद्ध")
