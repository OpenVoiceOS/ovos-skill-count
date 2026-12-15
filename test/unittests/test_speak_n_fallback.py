from types import SimpleNamespace

from ovos_number_parser import pronounce_number

from ovos_skill_count import CountSkill


def _spoken(lang, n, **kw):
    said = []
    CountSkill.speak_n(SimpleNamespace(speak=said.append), n, lang, **kw)
    return said


def test_numtag_writes_persian():
    assert _spoken("fa-IR", 3) == ["سه"]


def test_numtag_writer_reads_long_scale():
    assert _spoken("en-US", 10**9, short_scale=False) == ["one thousand million"]


def test_form_without_numtag_writer_falls_back_to_number_parser():
    # numtag writes no Aragonese ordinal and raises UnsupportedFormError
    assert _spoken("an", 3, ordinals=True) == [pronounce_number(3, lang="an", ordinals=True)]


def test_numtag_writes_occitan_ordinals():
    # numtag #883: Alibèrt/IEAA principis §36 p.37; Carrera p.12
    assert _spoken("oc-FR", 3, ordinals=True) == ["tresen"]
