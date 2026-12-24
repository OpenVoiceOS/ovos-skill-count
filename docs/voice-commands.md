# Voice commands
<!-- agent-hint
covers: the count_to_n intent, its options, its languages and the sentences that fail
source: ovos_skill_count/locale/, ovos_skill_count/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: counting.md
-->

This page lists what you can say to start a count, in each language of the skill.

The skill has one intent, `count_to_n.intent`. Its sample lines are in `ovos_skill_count/locale/<lang>/count_to_n.intent`.
The `{number}` slot in a sample line takes the number that you say.

## English sentences

| You say | What the skill does |
| :--- | :--- |
| "count to 10" | counts from 1 to 10 |
| "can you count to twenty-five" | counts from 1 to 25 |
| "start counting to 10" | counts from 1 to 10 |
| "count from one to three" | counts from 1 to 3 |
| "count forever" | counts until you stop it |
| "count to infinity" | counts until you stop it |

## Options

In the English sample lines, the options go at the end of the sentence.
The skill finds the option words in a `.voc` file of the language.
Without an option, the skill counts with cardinal numbers.

| Option | English example | Vocabulary file |
| :--- | :--- | :--- |
| ordinal numbers | "count to 3 using ordinal numbers" | `ordinal.voc` |
| cardinal numbers | "count to 3 with cardinal numbers" | `cardinal.voc` |
| long scale | "count to 3 in long scale" | `long_scale.voc` |
| short scale | "count to 3 using short scale" | `short_scale.voc` |

The long scale and the short scale give different names to large numbers, from a thousand million up.
A scale option sets how the skill reads your number and how it says the numbers.

The `de-DE` sample lines write "in langer skala", "in kurzer skala", "mittels langer skala" and "mittels kurzer skala".
The `oc-FR` sample lines write "amb l'escala longa" and "amb l'escala corta".
These words do not match `long_scale.voc` or `short_scale.voc`, so the skill ignores them.
In `oc-FR`, "en escala longa" and "en escala corta" work.

## Languages

A count without a limit needs a word from `infinity.voc` in your sentence.
Some sample lines of the intent hold no such word. For those lines, the skill says that it did not understand the number.
Issue [#8](https://github.com/OpenVoiceOS/ovos-skill-count/issues/8) reports that "count infinitely" does not count until you say "stop".

The table gives one sentence for each case. "none" in the last column means that each sample line without a limit works.
"not available" means that no sample line without a limit works.

| Language | Count to ten | Count without a limit | Sample line that fails |
| :--- | :--- | :--- | :--- |
| `pt-PT` | "contar até 10" | "contar para sempre" | "contar infinitamente" |
| `pt-BR` | "conte até 10" | "conte até o infinito" | "conte para sempre" |
| `es-CO` | "cuenta hasta 10" | "cuenta para siempre" | "cuenta infinitamente" |
| `fr-FR` | "compte jusqu'à 10" | "compte à l'infini" | none |
| `it-IT` | "conta fino a 10" | not available | "conta per sempre" |
| `de-DE` | "zähl bis 10" | "zähle unendlich weiter" | "zähle immer weiter" |
| `nl-NL` | "tel tot 10" | "tel oneindig" | "tel voor altijd" |
| `da-DK` | "tæl til 10" | "tæl for evigt" | none |
| `kab` | "ḥsu alamma 10" | "ḥsu war tilas" | "ḥsu i lebda" |
| `hi-IN` | not supported | not supported | not supported |
| `bn-IN` | not supported | not supported | not supported |
| `mwr` | not supported | not supported | not supported |
| `ca-ES` | "compta fins a 10" | "compta per sempre" | "compta infinitament" |
| `en-US` | "count to 10" | "count forever" | "count infinitely" |
| `es-ES` | "cuenta hasta 10" | "cuenta para siempre" | "cuenta infinitamente" |
| `eu-ES` | "zenbatu arte 10" | "zenbatu arte infinitua" | "zenbatu beti" |
| `fa-IR` | "تا 10 بشمار" | "تا ابد بشمار" | none |
| `gl-ES` | "conta ata 10" | "conta ata o infinito" | "conta para sempre" |
| `oc-FR` | "compta fins a 10" | "compta fins a infinit" | none |
| `pl-PL` | "policz do 10" | "licz w nieskończoność" | none |
| `ru-RU` | "посчитай до 10" | "считай вечно" | none |
| `sv-SE` | "räkna till 10" | "räkna för evigt" | "räkna för alltid" |

## Words that keep a sentence out

A `count_to_n.blacklist` file names words that exclude a sentence from the intent.
In `en-US`, these words are "plus", "minus", "divided by" and "multiplied by".

## Intent pipeline

Issue [#60](https://github.com/OpenVoiceOS/ovos-skill-count/issues/60) reports that the Padatious pipeline does not match "count to 3".

---
[Home](index.md) · [Next →](counting.md)
