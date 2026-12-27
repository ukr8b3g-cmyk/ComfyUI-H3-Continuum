"""Run real provider patch construction on CPU without loading a checkpoint."""
import importlib.util
import os
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest
import torch

from ComfyUI_H3_Continuum_Join import accelerator_signature as audit
from ComfyUI_H3_Continuum_Join import run_storage as storage
from . import test_v31_run_storage as cases
from . import test_v38_review_run_storage as review


def test_optional_provider_does_not_modify_ordinary_v6(monkeypatch):
    m = cases._Model()
    clip, vae = cases._Clip(), cases._VideoVAE()
    before = cases._sampling_contract(model=m, clip=clip, video_vae=vae)
    with monkeypatch.context() as patch:
        patch.setattr(storage, "accelerator_signature", lambda *_: None)
        assert cases._sampling_contract(model=m, clip=clip, video_vae=vae) == before
    assert before[1] and "minimax_h3_accelerator" not in before[0]["global"]["model"]


@pytest.mark.parametrize("missing", ["state", "wrappers", "both_keys"])
def test_partial_or_unknown_accelerator_fails_closed(missing):
    m = cases._Model()
    if missing != "state":
        m.model_options["transformer_options"] = {"h3_ref_kv_cache": SimpleNamespace(start_step=1)}
    if missing != "wrappers":
        m.wrappers = {"outer_sample": {"h3_ref_kv_cache": [lambda: None]}}
    contract, safe, reasons = cases._sampling_contract(model=m)
    assert contract and not safe and audit.ACCELERATOR_REASON in reasons


@pytest.fixture(scope="module")
def provider():
    root = os.environ.get("H3_ACCELERATOR_TEST_ROOT")
    if not root:
        pytest.skip("optional H3 Accelerator test provider not configured")
    path = Path(root) / "__init__.py"
    key = "continuum_test_accelerator"
    spec = importlib.util.spec_from_file_location(key, path, submodule_search_locations=[str(path.parent)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[key] = module
    try:
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.modules.pop(key + ".ref_kv_cache", None)
        sys.modules.pop(key, None)


class _Attention:
    heads = head_dim = qkv_proj = q_norm = k_norm = out_proj = comfy_attention = 1

    def __call__(self):
        raise AssertionError("signature tests must not run attention")


def patched(provider, preset):
    from comfy.model_patcher import ModelPatcher
    core = torch.nn.Module()
    core.diffusion_model = torch.nn.Linear(2, 2)
    core.diffusion_model.blocks = [SimpleNamespace(attn=_Attention()) for _ in range(4)]
    model = ModelPatcher(core, torch.device("cpu"), torch.device("cpu"))
    return provider.MiniMaxH3Accelerator.execute(model, preset)[0]


@pytest.mark.parametrize("preset", ["Balanced", "Reference Cache Only", "Max Speed"])
def test_accelerator_reuse_and_implementation_changes(provider, tmp_path, monkeypatch, preset):
    model = patched(provider, preset)
    clip, vae = cases._Clip(), cases._VideoVAE()

    def current():
        return cases._sampling_contract(model=model, clip=clip, video_vae=vae, reroll_from_chunk=0)

    contract, safe, _ = current()
    assert safe
    saved = review._persist(tmp_path, contract, prefix=1, review_unit=(1, 1),
                            updated_utc="2026-12-27T00:00:00+00:00")
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    cache = sys.modules[provider.__name__ + ".ref_kv_cache"]
    changes = [(cache.RefKVCacheState, "_requested_blocks"), (cache.RefKVCacheState, "run_block"),
               (cache, "_resolve_refresh_steps"), (cache._RefKVBlockPatch, "__call__")]
    if preset != "Reference Cache Only":
        changes.append((provider.ResidualForecastState, "_predict_stream"))
    for owner, attr in changes:
        with monkeypatch.context() as patch:
            patch.setattr(owner, attr, lambda *args: 0)
            new, safe, reasons = current()
            assert not safe and audit.ACCELERATOR_REASON in reasons
            assert saved.find_latest_review_head(new, resume_safe=safe) is None
    new, safe, _ = current()
    assert new == contract and safe
    assert saved.find_latest_review_head(new, resume_safe=safe)["validated_prefix_count"] == 1
    assert before == {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}


@pytest.mark.parametrize("change", ["order", "extra_attribute", "provider_file", "refresh",
                                    "duplicate", "block_index", "unrecognized_core_patch"])
def test_effective_patch_state_cannot_inherit_an_old_take(provider, monkeypatch, change):
    m = patched(provider, "Balanced")
    old, safe = storage._model_signature(m, "fixture")
    assert safe
    options = m.model_options["transformer_options"]
    state = options["h3_ref_kv_cache"]
    if change == "order":
        m.wrappers["diffusion_model"] = dict(reversed(list(m.wrappers["diffusion_model"].items())))
    elif change == "extra_attribute":
        state.future_option = 1
    elif change == "provider_file":
        monkeypatch.setattr(audit, "_MAIN", "9" * 64)
    elif change == "refresh":
        state.refresh_steps_str = "none"
    elif change == "duplicate":
        m.wrappers["outer_sample"]["h3_ref_kv_cache"] *= 2
    elif change == "block_index":
        options["patches_replace"]["dit"][("double_block", 0)].block_index = 3
    else:
        options["patches_replace"]["dit"][("double_block", 1)].previous = lambda *a: None
    new, safe = storage._model_signature(m, "fixture")
    assert new != old
    if change != "order":
        assert not safe
