# Counting
<!-- agent-hint
covers: how the skill reads the number, speaks the count, stops and handles sessions
source: ovos_skill_count/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: voice-commands.md
-->

This page says what happens after the intent matches.

## The number

The skill reads the number with [numtag](https://github.com/TigreGotico/numtag), in the language of your session.

Which number:

- It reads the number that the intent pipeline captured. Without a captured number, it reads the whole sentence.
- It takes the last number that it finds. "count from one to three" stops at 3.
- A number can be in digits or in words, so "count to half a dozen" counts to 6.
- An article alone, such as "a", is not a number.

The limit:

- It drops the decimal part of the number.
- A number below 1 gives no speech.
- The skill sets no upper limit.
- Without a number, the skill speaks the `failed_extract_number` dialog.

A sentence with a word from `infinity.voc` needs no number. The skill counts from 1 until you stop it.

## The speech

The skill writes each number in words with numtag.
When numtag has no words for a number in your language, the skill sends the digits to speech.
This also applies to ordinal numbers.
After each number, the skill waits one second and then sends the next one.

## Stop

Say "stop". The stop pipeline of OpenVoiceOS holds the stop phrases, not this skill.
The skill ends the count before the next number.

Each session has its own count. A stop from one session does not stop the count of a different session.

## One count for each session

Do not start a second count in a session while a count runs.
The two counts share one stop flag. They run at the same time, so you hear their numbers mixed. The first count that ends also stops the other one.

---
[← Prev](voice-commands.md) · [Home](index.md)
