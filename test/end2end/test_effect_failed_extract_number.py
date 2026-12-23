"""Effect-checking end-to-end coverage for the failed-extraction path.

An utterance with no number, like "conta fino a banana", must speak
``failed_extract_number`` and must not end in silence. This suite boots a real
MiniCroft with it-IT active, drives that utterance, and asserts the dialog is
actually spoken.
"""
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovoscope import CaptureSession
from ovoscope.routing import PIPELINE, TALLY, get_prototype_minicroft

SKILL_ID = "ovos-skill-count.openvoiceos"

INTENT = f"{SKILL_ID}:count_to_n"


def _spoken(mc, utterance, lang, session_id):
    session = Session(session_id)
    session.lang = lang
    session.pipeline = list(PIPELINE)
    session.blacklisted_intents = []
    msg = Message(
        "recognizer_loop:utterance",
        {"utterances": [utterance], "lang": lang},
        {"session": session.serialize(), "source": "A", "destination": "B"},
    )
    capture = CaptureSession(mc, eof_msgs=["mycroft.skill.handler.complete"])
    capture.capture(msg, timeout=20)
    messages = capture.finish()
    TALLY.assert_routed(utterance, INTENT, [m.msg_type for m in messages])
    return [
        m.data.get("meta", {}).get("dialog")
        for m in messages
        if m.msg_type in ("speak", "ovos.utterance.speak")
    ]


def test_non_number_utterance_speaks_failed_extract_number_dialog_it_it():
    mc = get_prototype_minicroft([SKILL_ID], lang="it-IT")
    try:
        dialogs = _spoken(mc, "conta fino a banana", "it-IT", "e2e-count-it-banana")
        assert dialogs == ["failed_extract_number"], (
            f"expected the skill to speak 'failed_extract_number', got {dialogs!r}"
        )
    finally:
        mc.stop()
