# Count Skill
<!-- agent-hint
covers: what the count skill does, how to install it and what to say
source: ovos_skill_count/__init__.py, ovos_skill_count/locale/en-US/, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill counts aloud from 1 to the number that you say. It can also count until you say "stop".

## Install

```bash
uv pip install --prerelease=allow ovos-skill-count
```

Use `--prerelease=allow` because these pages describe the alpha releases, and the stable release on PyPI is older.
Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.
The skill needs no internet connection.

## What to say

| You say | Result | It answers |
| :--- | :--- | :--- |
| "count to 3" | counts from 1 to 3 | "one", "two", "three" |
| "count to 3 using ordinal numbers" | counts with ordinal numbers | "first", "second", "third" |
| "can you count to twenty-five" | counts from 1 to 25 | each number in words |
| "count forever" | counts until you stop it | each number in words |
| "count to banana" | does not count | "I couldn't understand what number you wanted me to count up to" |

In other languages you say "contar até 10" (pt-PT), "cuenta hasta 10" (es-CO) or "compte jusqu'à 10" (fr-FR).
To end a count, say "stop".

## Settings

The skill has no settings.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voice commands](docs/voice-commands.md) | the sentences, the options, the languages and their limits |
| [Counting](docs/counting.md) | how the skill reads the number, speaks the count and stops |

The [technical manual](https://openvoiceos.github.io/beta-technical-manual/stop-pipeline/) explains how OpenVoiceOS stops a skill.

## Credits

[numtag](https://github.com/TigreGotico/numtag) reads and writes the numbers.

## License

Apache-2.0. See [LICENSE](LICENSE).
