"""An unsaved voice choice must survive a refresh of the browser's voice list."""
import re
from pathlib import Path

SRC = (Path(__file__).resolve().parents[1] / "extension" / "options.js").read_text(encoding="utf-8")


def _fill_voices():
    m = re.search(r"function fillVoices\(\)\s*\{(.*?)\n\}", SRC, re.S)
    assert m, "fillVoices() not found"
    return m.group(1)


def test_change_on_voice_sets_flag():
    assert re.search(r"let voiceEdited = false;", SRC)
    assert re.search(r"\$\('#voice'\)\.addEventListener\('change',\s*\(\)\s*=>\s*\{\s*voiceEdited = true;\s*\}\)", SRC)


def test_fill_voices_keeps_unsaved_choice():
    body = _fill_voices()
    assert "voiceEdited ? sel.value" in body
    # the current choice is read before the list is rebuilt
    assert body.index("voiceEdited ? sel.value") < body.index("sel.innerHTML")


def test_unknown_voice_falls_back_to_automatic():
    body = _fill_voices()
    assert re.search(r"sel\.value = .*\? preferred : ''", body)


def test_saving_clears_flag():
    assert re.search(r"voiceEdited = false;[^\n]*\n", SRC.split("function fillVoices")[1])
