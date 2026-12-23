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
    for word in quoted(answer):
        check(word in dialog or f'"{word}"' in spoken,
              f"README: '{word}' is in no dialog file and no effect test")
    if "ordinal" in sentence:
        check(has_voc(sentence, "en-US", "ordinal"), f"README: '{sentence}' is not ordinal")
    if "until you stop" in result:
        check(has_voc(sentence, "en-US", "infinity"), f"README: '{sentence}' has no infinity word")
other = read("README.md").split("In other languages you say", 1)[1].split("\n", 1)[0]
for sentence, lang in re.findall(r'"([^"]+)" \(([\w-]+)\)', other):
    check(is_sample(sentence, lang), f"README: '{sentence}' is no {lang} sample")

# --- English sentences and options --------------------------------------
for say, does in rows("docs/voice-commands.md", "English sentences"):
    sentence = quoted(say)[0]
    check(is_sample(sentence, "en-US"), f"English: '{sentence}' is no sample")
    check(has_voc(sentence, "en-US", "infinity") == ("until you stop" in does),
          f"English: '{sentence}' does not '{does}'")
for _, example, voc in rows("docs/voice-commands.md", "Options"):
    sentence, voc = quoted(example)[0], voc.strip("`").removesuffix(".voc")
    check(is_sample(sentence, "en-US"), f"Options: '{sentence}' is no sample")
    check(has_voc(sentence, "en-US", voc), f"Options: '{sentence}' has no {voc} word")

# --- the German scale words ----------------------------------------------
for sentence, voc in (("in langer skala", "long_scale"), ("in kurzer skala", "short_scale")):
    check(any(s.endswith(sentence) for s in samples("de-DE")), f"de-DE: no sample with '{sentence}'")
    check(not has_voc(sentence, "de-DE", voc), f"de-DE: '{sentence}' matches {voc}.voc")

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
