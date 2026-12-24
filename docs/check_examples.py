#!/usr/bin/env python3
"""Compare the tables of the README and docs/ with the source files.

Standard library only; it reads the files and imports no skill code.
"""
import ast
import re
import string
import sys
import tomllib
import unicodedata
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_skill_count"
LOCALE = PKG / "locale"
# the characters that OVOSSkill.voc_match removes, with the combining marks
PUNCT = set(string.punctuation) - {"{", "}"}
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL",
           "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]

errors = []
checked = 0


def check(ok, message):
    global checked
    checked += 1
    if not ok:
        errors.append(message)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def lines(path):
    if not path.is_file():
        return []
    return [" ".join(l.split()) for l in path.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]


def expand(template):
    """Every sentence of a template with (a|b) and [optional] parts."""
    group = re.search(r"\(([^()\[\]]*)\)|\[([^()\[\]]*)\]", template)
    if not group:
        return [" ".join(template.split())]
    options = group[1].split("|") if group[1] is not None else ["", *group[2].split("|")]
    return [s for o in options
            for s in expand(template[:group.start()] + o + template[group.end():])]


@lru_cache(maxsize=None)
def samples(lang):
    return frozenset(s for line in lines(LOCALE / lang / "count_to_n.intent")
                     for s in expand(line.lower()))


def is_sample(sentence, lang):
    sentence = sentence.lower()
    if sentence in samples(lang):
        return True
    return any(re.fullmatch(re.escape(s).replace(re.escape("{number}"), r"\S+"), sentence)
               for s in samples(lang) if "{number}" in s)


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if c not in PUNCT and unicodedata.category(c) != "Mn")


@lru_cache(maxsize=None)
def vocabulary(lang, name):
    return tuple(plain(s) for line in lines(LOCALE / lang / f"{name}.voc")
                 for s in expand(line.lower()))


def has_voc(sentence, lang, name):
    text = plain(sentence.lower())
    return any(re.search(rf"\b{re.escape(v)}\b", text) for v in vocabulary(lang, name))


def open_ended(lang):
    """Sample lines that carry no number."""
    return sorted(s for s in samples(lang) if "{number}" not in s and not re.search(r"\d", s))


def rows(page, heading):
    section = read(page).split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    table = [l for l in section.splitlines() if l.startswith("|")]
    return [[c.strip() for c in l.strip("|").split("|")] for l in table[2:]]


def quoted(cell):
    return re.findall(r'"([^"]+)"', cell)


def effect(sentence, words):
    """An effect test gives this list for this sentence."""
    spoken_list = "[" + ", ".join(f'"{w}"' for w in words) + "]"
    return re.search(rf'"{re.escape(sentence)}"[^\[\]]*{re.escape(spoken_list)}', spoken) is not None


def count_end(sentence):
    """The last number of an English sentence on the pages."""
    values = {"one": 1, "three": 3, "twenty-five": 25}
    found = [int(w) if w.isdigit() else values[w]
             for w in sentence.split() if w.isdigit() or w in values]
    return found[-1] if found else None


def check_result(sentence, result):
    """A "Result" cell agrees with the sentence and its vocabulary words."""
    end = re.fullmatch(r"counts from 1 to (\d+)", result)
    endless = has_voc(sentence, "en-US", "infinity")
    if end:
        ok = not endless and count_end(sentence) == int(end[1])
    elif result == "counts until you stop it":
        ok = endless
    elif result == "counts with ordinal numbers":
        ok = not endless and has_voc(sentence, "en-US", "ordinal")
    else:
        ok = result == "does not count" and not endless and count_end(sentence) is None
    check(ok, f"'{sentence}' does not give '{result}'")


# --- package, entry point, handler --------------------------------------
project = tomllib.loads(read("pyproject.toml"))["project"]
source = read("ovos_skill_count/__init__.py")
check(f"--prerelease=allow {project['name']}\n" in read("README.md"),
      "README: the install line does not name the package")
entry = next(iter(project["entry-points"]["opm.skill"]))
check(f"`{entry}`" in read("AGENTS.md"), f"AGENTS.md: entry point {entry} is missing")
tree = ast.parse(source)
sleeps = [n.args[0].value for n in ast.walk(tree)
          if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "sleep"]
check(sleeps and set(sleeps) == {1} and "waits one second" in read("docs/counting.md"),
      f"counting.md: the source sleeps {sleeps}")
check("self.settings" not in source and "The skill has no settings." in read("README.md"),
      "README: the settings statement does not match the source")
check('@intent_handler("count_to_n.intent")' in source, "intent name changed")
check('speak_dialog("failed_extract_number")' in source, "dialog name changed")

# --- README "What to say" -----------------------------------------------
spoken = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "test/end2end").glob("test_effect_*.py"))
dialog = lines(LOCALE / "en-US" / "failed_extract_number.dialog")
for say, result, answer in rows("README.md", "What to say"):
    sentence = quoted(say)[0]
    check(is_sample(sentence, "en-US"), f"README: '{sentence}' is no en-US sample")
    words = quoted(answer)
    if words:
        check(all(w in dialog for w in words) or effect(sentence, words),
              f"README: no dialog file and no effect test gives {words} for '{sentence}'")
    check_result(sentence, result)
other = read("README.md").split("In other languages you say", 1)[1].split("\n", 1)[0]
for sentence, lang in re.findall(r'"([^"]+)" \(([\w-]+)\)', other):
    check(is_sample(sentence, lang), f"README: '{sentence}' is no {lang} sample")

# --- English sentences and options --------------------------------------
for say, does in rows("docs/voice-commands.md", "English sentences"):
    sentence = quoted(say)[0]
    check(is_sample(sentence, "en-US"), f"English: '{sentence}' is no sample")
    check_result(sentence, does)
for _, example, voc in rows("docs/voice-commands.md", "Options"):
    sentence, voc = quoted(example)[0], voc.strip("`").removesuffix(".voc")
    check(is_sample(sentence, "en-US"), f"Options: '{sentence}' is no sample")
    check(has_voc(sentence, "en-US", voc), f"Options: '{sentence}' has no {voc} word")

# --- the scale words of de-DE and oc-FR -----------------------------------
page = read("docs/voice-commands.md")
for lang, sentence, voc, works in (
        ("de-DE", "in langer skala", "long_scale", False),
        ("de-DE", "in kurzer skala", "short_scale", False),
        ("de-DE", "mittels langer skala", "long_scale", False),
        ("de-DE", "mittels kurzer skala", "short_scale", False),
        ("oc-FR", "amb l'escala longa", "long_scale", False),
        ("oc-FR", "amb l'escala corta", "short_scale", False),
        ("oc-FR", "en escala longa", "long_scale", True),
        ("oc-FR", "en escala corta", "short_scale", True)):
    check(f'"{sentence}"' in page, f"voice-commands.md: '{sentence}' is missing")
    check(any(s.endswith(sentence) for s in samples(lang)), f"{lang}: no sample with '{sentence}'")
    check(has_voc(sentence, lang, voc) == works,
          f"{lang}: the page is wrong about '{sentence}' and {voc}.voc")

# --- counting.md examples -------------------------------------------------
counting = read("docs/counting.md")
unit = read("test/unittests/test_count_target.py")
check('"count from one to three" stops at 3' in counting
      and '("en-US", "count from one to three", 3)' in unit,
      "counting.md: 'count from one to three' is not the test_count_target.py row")
check('"count to half a dozen" counts to 6' in counting
      and effect("count to half a dozen", ["one", "two", "three", "four", "five", "six"]),
      "counting.md: 'count to half a dozen' is not the effect test row")
check("It takes the last number" in counting and "return mentions[-1]" in source,
      "counting.md: the source does not take the last number")
check("It drops the decimal part" in counting and "int(Fraction(mention.value))" in source,
      "counting.md: the source does not drop the decimal part")

# --- languages ------------------------------------------------------------
shipped = {d.name for d in LOCALE.iterdir() if d.is_dir()}
table = rows("docs/voice-commands.md", "Languages")
listed = [r[0].strip("`") for r in table]
expected = LEADERS + sorted(shipped - set(LEADERS))
check(listed == expected, f"Languages: rows {listed} are not {expected}")
for code, ten, endless, fails in table:
    lang = code.strip("`")
    if lang not in shipped:
        check({ten, endless, fails} == {"not supported"}, f"{lang}: has no locale")
        continue
    bad = [s for s in open_ended(lang) if not has_voc(s, lang, "infinity")]
    good = len(open_ended(lang)) - len(bad)
    print(f"{lang}: {len(samples(lang))} samples, {good} work without a limit, {len(bad)} fail")
    sentence = (quoted(ten) or [""])[0]
    check("10" in sentence and is_sample(sentence, lang), f"{lang}: '{ten}' is no sample")
    if quoted(endless):
        sentence = quoted(endless)[0].lower()
        check(sentence in samples(lang) and has_voc(sentence, lang, "infinity"),
              f"{lang}: '{sentence}' does not count without a limit")
    else:
        check(good == 0, f"{lang}: {good} samples count without a limit")
    if quoted(fails):
        check(quoted(fails)[0].lower() in bad, f"{lang}: {fails} is not a failing sample")
    else:
        check(not bad, f"{lang}: {len(bad)} samples fail, for example {bad[:1]}")

# --- blacklist --------------------------------------------------------------
section = read("docs/voice-commands.md").split("## Words that keep a sentence out\n", 1)[1]
words = quoted(section.split("\n## ", 1)[0])
blacklist = lines(LOCALE / "en-US" / "count_to_n.blacklist")
check(words == blacklist, f"blacklist: page {words}, file {blacklist}")

for error in errors:
    print(f"DIFF: {error}")
print(f"compared {checked} items, {len(errors)} differences")
sys.exit(1 if errors else 0)
