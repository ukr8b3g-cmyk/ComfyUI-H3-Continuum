"""CPU-only tests for diagnostics. Never load a QuantFunc engine."""
import os
from pathlib import Path
import sys
import types

import pytest

from ComfyUI_H3_Continuum_Join.v2 import sequence
from ComfyUI_H3_Continuum_Join.v3 import driving_nodes
from . import test_v35_context_sampler as capture


def _native(monkeypatch, path):
    name = "fixture.qf_internal.model_patchers.families.h3"
    module = types.ModuleType(name)
    module.__file__ = str(path)
    module.QFH3Model = type("QFH3Model", (), {"__module__": name})
    monkeypatch.setitem(sys.modules, name, module)
    model = capture._model()
    model.model = module.QFH3Model()
    return model


def test_unrelated_or_new_backend_not_diagnosed(monkeypatch, tmp_path):
    path = tmp_path / "h3.py"
    path.write_bytes(b"other backend")
    assert sequence._quantfunc_mask_advisory(capture._model()) is None
    assert sequence._quantfunc_mask_advisory(_native(monkeypatch, path)) is None


def test_known_native_source_is_diagnostic_only(monkeypatch):
    path = os.environ.get("H3_QUANTFUNC_H3_TEST_SOURCE")
    if not path:
        pytest.skip("optional QuantFunc H3 source fixture not configured")
    model = _native(monkeypatch, Path(path))
    assert "Compatibility" in sequence._quantfunc_mask_advisory(model)


@pytest.mark.parametrize("mode", ["Standard", "Compatibility"])
@pytest.mark.parametrize("audio", [False, True])
@pytest.mark.parametrize("continuity", driving_nodes.CONTINUITY_OPTIONS)
def test_advisory_follows_actual_mask(monkeypatch, mode, audio, continuity, caplog):
    transport = driving_nodes._resolve_v36_continuation_transport(
        continuation_backend=mode, continuity=continuity, audio_continuity=audio)[0]
    original = sequence.run_sequence
    masks = []

    def sample(**kwargs):
        masks.append(kwargs["latent"].get("noise_mask") is not None)
        return kwargs["latent"]

    def run(**kwargs):
        kwargs.update(continuity=continuity, audio_continuity=audio)
        monkeypatch.setattr(sequence, "sample_chunk", sample)
        return original(**kwargs)

    monkeypatch.setattr(sequence, "run_sequence", run)
    monkeypatch.setattr(sequence, "_quantfunc_mask_advisory", lambda _: "native H3 mask warning")
    result = capture._capture_sequence(monkeypatch, terminal=False, continuation_transport=transport)
    masked = mode == "Standard" and (not audio or continuity == driving_nodes.CONTINUITY_OPTIONS[0])
    assert masks == [False, masked]
    assert caplog.messages.count("native H3 mask warning") == int(masked)
    assert result[3].count("native H3 mask warning") == int(masked)
