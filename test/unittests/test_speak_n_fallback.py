from types import SimpleNamespace

from ovos_number_parser import pronounce_number

from ovos_skill_count import CountSkill


def _spoken(lang, n, **kw):
    said = []
    CountSkill.speak_n(SimpleNamespace(speak=said.append), n, lang, **kw)
    return said


def test_language_without_numtag_writer_falls_back_to_number_parser():
    assert _spoken("fa-IR", 3) == [pronounce_number(3, lang="fa-IR")]


def test_numtag_writer_reads_long_scale():
    assert _spoken("en-US", 10**9, short_scale=False) == ["one thousand million"]


def test_form_without_numtag_writer_falls_back_to_number_parser():
    # numtag writes no Aragonese ordinal and raises UnsupportedFormError
    assert _spoken("an", 3, ordinals=True) == [pronounce_number(3, lang="an", ordinals=True)]


def test_numtag_writes_occitan_ordinals():
    # Carrera, Elements bàsics de llengua occitana (2010), p. 12: "Els ordinals es formen,
    # amb l'excepció de primièr i de segond, amb el sufix -en: tresen, seten, centen..."
    assert _spoken("oc-FR", 3, ordinals=True) == ["tresen"]


def test_digits_when_no_library_has_words(monkeypatch):
    def no_words(*args, **kwargs):
        raise ValueError("no words")
    # another test module reloads the package, so patch the globals this class reads
    monkeypatch.setitem(CountSkill.speak_n.__globals__, "spell", no_words)
    monkeypatch.setitem(CountSkill.speak_n.__globals__, "pronounce_number", no_words)
    assert _spoken("da-DK", 10**21) == [str(10**21)]
