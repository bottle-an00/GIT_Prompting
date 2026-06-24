from promptgen.techniques import TECHNIQUES, get_technique_names, get_technique


def test_techniques_count():
    assert len(TECHNIQUES) == 11


def test_all_techniques_have_required_fields():
    for t in TECHNIQUES:
        assert "id" in t
        assert "name" in t
        assert "description" in t
        assert "instruction" in t


def test_get_technique_names_returns_all_names():
    names = get_technique_names()
    assert len(names) == 11
    assert "Few-shot" in names


def test_get_technique_by_id():
    t = get_technique("few_shot")
    assert t["name"] == "Few-shot"
    assert len(t["instruction"]) > 0


def test_get_technique_invalid_id_raises():
    import pytest
    with pytest.raises(KeyError):
        get_technique("nonexistent")
