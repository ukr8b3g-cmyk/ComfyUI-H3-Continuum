from __future__ import annotations

import copy
import json
from types import SimpleNamespace

import torch
import pytest
import ctypes
import ComfyUI_H3_Continuum_Join.run_storage as run_storage_module

from ComfyUI_H3_Continuum_Join.run_storage import (
    RunStorageController,
    RunStorageError,
    _hash,
    _resume_session_settings,
    _apply_nonce_contract,
    _fsync_file,
    _pid_exists_windows,
    _manifest_sampling_identity,
    automatic_project_key,
    build_sampling_contract,
    resolve_run_storage_name,
    revision_identity,
)
from ComfyUI_H3_Continuum_Join.reference import (
    REFERENCE_SIZE_MATCH_OUTPUT,
    ReferenceAssets,
)
from ComfyUI_H3_Continuum_Join.graph_contract import (
    CHECKPOINT_FL2VA,
    CHECKPOINT_REF2VA,
    build_upstream_graph_contract,
    classify_h3_checkpoint,
)
from ComfyUI_H3_Continuum_Join.state import make_plan
from ComfyUI_H3_Continuum_Join.v2.prompts import make_prompt_plan, prompt_hash
from ComfyUI_H3_Continuum_Join.v2.session import make_chunk_entry
from ComfyUI_H3_Continuum_Join.v3.nodes import _validate_regenerate_storage
from ComfyUI_H3_Continuum_Join.v3.reference_routing import (
    REFERENCE_SLOT_IDS, compile_reference_routing_schedule,
)
from ComfyUI_H3_Continuum_Join.v3.reference_runtime import ReferenceInputSet, ReferenceRoutingRuntime
from ComfyUI_H3_Continuum_Join.v3.reference_storage_contract import build_reference_storage_plan


class _Nested:
    def __init__(self, parts):
        self.parts = parts

    def unbind(self):
        return self.parts


def _entry(position: int, *, prompt: str = "same fixed prompt"):
    continuation = position > 0
    frame_count = 141 if continuation else 124
    video_t = 42 if continuation else 37
    audio_t = 235 if continuation else 207
    plan = make_plan(
        continuation=continuation,
        clip_index=position + 1,
        total_frames=frame_count,
        trim_frames=22 if continuation else 0,
        width=96,
        height=64,
        context_frames=22 if continuation else 0,
        state_capacity_frames=39,
        requested_extend_seconds=5,
        debug=False,
    )
    return make_chunk_entry(
        latent={
            "samples": _Nested(
                (
                    torch.full((1, 24, video_t, 4, 6), float(position)),
                    torch.full((1, 32, 2, audio_t), float(position)),
                )
            )
        },
        plan=plan,
        prompt=prompt,
        prompt_hash=str(position + 1) * 64,
        seed=100 + position,
        context_frames=22 if continuation else 0,
        motion_score=float(position),
        reused=False,
    )


def _controller(tmp_path, *, chunk_count: int = 3):
    controller = RunStorageController("run-storage-test")
    controller.revisions_root = tmp_path / "revisions"
    controller.revision_id = "revision-test"
    controller.revision_root = controller.revisions_root / controller.revision_id
    hashes = [f"contract-{position}" for position in range(chunk_count)]
    controller.contract = {
        "chunk_count": chunk_count,
        "chunk_contract_hashes": hashes,
    }
    controller.prompts = ["same fixed prompt"] * chunk_count
    controller.manifest = {
        "contract": controller.contract,
        "chunks": [],
        "status": "in_progress",
    }
    return controller, hashes


def test_three_chunks_are_committed_to_distinct_files(tmp_path):
    controller, _ = _controller(tmp_path)
    source_entries = [_entry(position) for position in range(3)]

    for position, entry in enumerate(source_entries):
        controller.commit_chunk(entry, position=position)

    chunks_root = controller.revision_root / "chunks"
    raw_names = [path.name for path in chunks_root.glob("*.safetensors")]
    assert len(raw_names) == 3
    assert all(name.startswith("r-txn-") for name in raw_names)
    assert all(len(name) <= 61 for name in raw_names)
    assert sorted(name.rsplit("-", 2)[-2] for name in raw_names) == [
        "chunk",
        "chunk",
        "chunk",
    ]
    records = controller.manifest["chunks"]
    assert [record["sequence_index"] for record in records] == [0, 1, 2]
    assert [record["entry"]["sequence_index"] for record in records] == [0, 1, 2]
    assert all(len(record["file_sha256"]) == 64 for record in records)
    assert [entry["sequence_index"] for entry in source_entries] == [0, 0, 0]

    persisted = json.loads(controller._manifest_path().read_text(encoding="utf-8"))
    assert [record["filename"] for record in persisted["chunks"]] == [
        record["filename"] for record in records
    ]
    assert [name[-22:] for name in (record["filename"] for record in records)] == [
        "chunk-0001.safetensors",
        "chunk-0002.safetensors",
        "chunk-0003.safetensors",
    ]


def test_interrupted_fixed_prompt_run_resumes_the_correct_prefix(tmp_path):
    first, hashes = _controller(tmp_path)
    first.commit_chunk(_entry(0), position=0)
    first.commit_chunk(_entry(1), position=1)

    resumed, _ = _controller(tmp_path)
    resumed.manifest = json.loads(first._manifest_path().read_text(encoding="utf-8"))
    entries, records = resumed._valid_prefix(resumed.manifest, hashes)

    assert [entry["seed"] for entry in entries] == [100, 101]
    assert [entry["clip_index"] for entry in entries] == [1, 2]
    assert [record["filename"][-22:] for record in records] == [
        "chunk-0001.safetensors",
        "chunk-0002.safetensors",
    ]

    resumed.commit_chunk(_entry(2), position=2)
    assert [record["filename"][-22:] for record in resumed.manifest["chunks"]] == [
        "chunk-0001.safetensors",
        "chunk-0002.safetensors",
        "chunk-0003.safetensors",
    ]


def test_fsync_file_accepts_a_completed_file_on_windows(tmp_path):
    target = tmp_path / "chunk.tmp"
    target.write_bytes(b"complete")
    _fsync_file(target)


def test_json_manifest_replace_retries_transient_windows_access_denied(tmp_path, monkeypatch):
    target = tmp_path / "manifest.json"
    original_replace = run_storage_module.os.replace
    calls = []

    def transient_replace(source, destination):
        calls.append((source, destination))
        if len(calls) < 3:
            raise PermissionError(5, "synthetic access denied", str(destination))
        return original_replace(source, destination)

    monkeypatch.setattr(run_storage_module.os, "replace", transient_replace)
    sleeps = []
    monkeypatch.setattr(run_storage_module.time, "sleep", sleeps.append)

    run_storage_module._write_json(target, {"revision": "new"})

    assert json.loads(target.read_text(encoding="utf-8")) == {"revision": "new"}
    assert len(calls) == 3
    assert sleeps == [0.02, 0.05]
    assert not list(tmp_path.glob(".manifest.json.*.tmp"))


def test_json_manifest_replace_keeps_existing_manifest_after_permanent_access_denied(
    tmp_path, monkeypatch
):
    target = tmp_path / "manifest.json"
    target.write_text('{"revision": "old"}\n', encoding="utf-8")

    def permanent_replace(source, destination):
        raise PermissionError(5, "synthetic permanent access denied", str(destination))

    monkeypatch.setattr(run_storage_module.os, "replace", permanent_replace)
    monkeypatch.setattr(run_storage_module.time, "sleep", lambda _: None)

    with pytest.raises(RunStorageError, match="atomic manifest replace failed") as error:
        run_storage_module._write_json(target, {"revision": "new"})

    assert "src_exists=True" in str(error.value)
    assert "dst_exists=True" in str(error.value)
    assert json.loads(target.read_text(encoding="utf-8")) == {"revision": "old"}
    assert not list(tmp_path.glob(".manifest.json.*.tmp"))


def test_chunk_sha256_rejects_same_size_corruption(tmp_path):
    controller, _ = _controller(tmp_path)
    controller.commit_chunk(_entry(0), position=0)
    record = controller.manifest["chunks"][0]
    target = controller.revision_root / "chunks" / record["filename"]
    payload = bytearray(target.read_bytes())
    payload[-1] ^= 1
    target.write_bytes(payload)
    with pytest.raises(Exception, match="SHA-256 mismatch"):
        controller._load_entry(record, "same fixed prompt")


def test_automatic_storage_name_is_stable_for_sampler_node():
    first = resolve_run_storage_name(
        project_id="", legacy_run_name="", automatic_key="242"
    )
    second = resolve_run_storage_name(
        project_id="", legacy_run_name="", automatic_key="242"
    )
    assert first == second
    assert first.startswith("run_auto_")


@pytest.mark.parametrize("exit_code,query_success,expected", [(259, True, True), (0, True, False), (1, True, False), (0, False, True)])
def test_windows_pid_probe_uses_open_process(monkeypatch, exit_code, query_success, expected):
    class Function:
        def __init__(self, result):
            self.result = result
            self.argtypes = None
            self.restype = None

        def __call__(self, *args):
            if len(args) == 2:
                args[1]._obj.value = exit_code
            return self.result

    class Kernel32:
        OpenProcess = Function(123)
        CloseHandle = Function(True)
        GetExitCodeProcess = Function(query_success)

    monkeypatch.setattr(ctypes, "WinDLL", lambda *args, **kwargs: Kernel32(), raising=False)
    monkeypatch.setattr(ctypes, "set_last_error", lambda value: None, raising=False)
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 0, raising=False)
    assert _pid_exists_windows(12345) is expected


def test_automatic_project_key_ignores_settings_but_tracks_topology():
    prompt = _prompt_graph()
    first = automatic_project_key(prompt, "42")
    prompt["10"]["inputs"]["unet_name"] = "different-model.safetensors"
    assert automatic_project_key(prompt, "42") == first
    prompt["42"]["inputs"]["model"] = ["10", 0]
    assert automatic_project_key(prompt, "42") != first


def test_regenerate_from_requires_run_storage():
    _validate_regenerate_storage("Off", 0)
    _validate_regenerate_storage("Save + Auto Resume", 2)
    with pytest.raises(ValueError, match="requires Run Storage"):
        _validate_regenerate_storage("Off", 2)


def _sample_function(*args, **kwargs):
    return None


class _Sampler:
    sampler_function = _sample_function
    extra_options = {}
    inpaint_options = {}


class _Patcher:
    def __init__(self, model):
        self.model = model
        self.wrappers = {}
        self.patches = {}
        self.object_patches = {}
        self.model_options = {}


class _Model:
    def __init__(self):
        self.model = SimpleNamespace(diffusion_model=torch.nn.Linear(2, 2))
        self.wrappers = {}
        self.patches = {}
        self.model_options = {}

    def model_dtype(self):
        return torch.float32

    def model_size(self):
        return 4


class _Clip:
    def __init__(self):
        self.cond_stage_model = torch.nn.Linear(2, 2)
        self.patcher = _Patcher(self.cond_stage_model)
        core = SimpleNamespace(
            name_or_path="minimax-qwen",
            vocab_size=100,
            model_max_length=1024,
            padding_side="right",
            truncation_side="right",
            bos_token_id=1,
            eos_token_id=2,
            pad_token_id=0,
        )
        self.tokenizer = SimpleNamespace(
            qwen3vl_32b=SimpleNamespace(tokenizer=core)
        )
        self.tokenizer_options = {}
        self.layer_idx = None
        self.use_clip_schedule = False


class _VideoVAE:
    def __init__(self):
        self.first_stage_model = torch.nn.Linear(2, 2)
        self.patcher = _Patcher(self.first_stage_model)
        self.vae_dtype = torch.float16
        self.latent_channels = 24
        self.downscale_ratio = 16
        self.upscale_ratio = 16


class _AudioVAE:
    def __init__(self):
        self.first_stage_model = torch.nn.Linear(2, 2)
        self.patcher = _Patcher(self.first_stage_model)
        self.vae_dtype = torch.float32
        self.audio_sample_rate = 32000
        self.latent_channels = 32


def _sampling_contract(
    *, model=None, clip=None, video_vae=None, sampler=None, reroll_nonce=0,
    conditioning_mode="i2va", first_frame_hash="a" * 64,
    last_frame_hash="", reference_contract=None,
    upstream_graph_contract=None, upstream_graph_safe=None,
    upstream_graph_reasons=None,
    execution_semantics=None,
    reference_audio_contract=None,
    reference_audio_vae=None, prompt_hashes=None,
    chunks=3, reroll_from_chunk=2,
    reference_storage_plan=None,
):
    default_hashes = [str(index) * 64 for index in range(1, int(chunks) + 1)]
    return build_sampling_contract(
        model=model or _Model(),
        model_fingerprint_value="f" * 64,
        clip=clip or _Clip(),
        video_vae=video_vae or _VideoVAE(),
        sampler=sampler or _Sampler(),
        sigmas=torch.tensor([1.0, 0.0]),
        prompt_plan={
            "chunks": int(chunks),
            "hashes": list(prompt_hashes or default_hashes),
            "mode": "list",
        },
        width=96,
        height=64,
        chunk_seconds=5.0,
        continuity="Balanced",
        audio_continuity=True,
        base_seed=1,
        reroll_from_chunk=int(reroll_from_chunk),
        reroll_nonce=reroll_nonce,
        first_frame_hash=first_frame_hash,
        last_frame_hash=last_frame_hash,
        strict_compatibility=True,
        reference_contract=reference_contract,
        conditioning_mode=conditioning_mode,
        upstream_graph_contract=upstream_graph_contract,
        upstream_graph_safe=upstream_graph_safe,
        upstream_graph_reasons=upstream_graph_reasons,
        execution_semantics=execution_semantics,
        reference_audio_contract=reference_audio_contract,
        reference_audio_vae=reference_audio_vae,
        reference_storage_plan=reference_storage_plan,
    )


def _persist_contract_prefix(tmp_path, contract, *, count):
    controller = RunStorageController("extend-prefix")
    controller.revisions_root = tmp_path / "revisions"
    controller.revision_id, controller.contract_sha256 = revision_identity(contract)
    controller.revision_root = controller.revisions_root / controller.revision_id
    controller.contract = contract
    controller.prompts = [f"prompt {index + 1}" for index in range(int(count))]
    controller.manifest = {
        "contract": contract,
        "chunks": [],
        "status": "in_progress",
    }
    for position in range(int(count)):
        controller.commit_chunk(
            _entry(position, prompt=controller.prompts[position]),
            position=position,
        )
    return controller


def _load_compatible_prefix(tmp_path, stored, current):
    controller = RunStorageController("extend-prefix")
    controller.revisions_root = tmp_path / "revisions"
    controller.contract = current
    controller.prompts = [
        f"prompt {index + 1}" for index in range(int(current["chunk_count"]))
    ]
    entries, records = controller._valid_prefix(
        stored.manifest, current["chunk_contract_hashes"]
    )
    return controller, entries, records


def _legacy_none_final_contract(contract):
    legacy = copy.deepcopy(contract)
    legacy["last_frame_hash"] = "none"
    legacy["chunk_contracts"][-1]["last_frame_hash"] = "none"
    legacy["chunk_contract_hashes"][-1] = _hash(legacy["chunk_contracts"][-1])
    return legacy


@pytest.mark.parametrize("absent", [None, "", "none", "null", " NONE ", " NULL "])
def test_absent_last_frame_hash_is_canonical_for_every_chunk(absent):
    contract, safe, reasons = _sampling_contract(
        last_frame_hash=absent,
        chunks=3,
        reroll_from_chunk=3,
    )

    assert safe, reasons
    assert contract["last_frame_hash"] == ""
    assert [item["last_frame_hash"] for item in contract["chunk_contracts"]] == [
        "",
        "",
        "",
    ]


def test_i2va_two_to_three_reuses_both_canonical_prefix_chunks(tmp_path):
    model, clip, video_vae, sampler = _Model(), _Clip(), _VideoVAE(), _Sampler()
    common = {
        "model": model,
        "clip": clip,
        "video_vae": video_vae,
        "sampler": sampler,
    }
    stored_contract, safe, reasons = _sampling_contract(
        **common, chunks=2, reroll_from_chunk=0, last_frame_hash=""
    )
    assert safe, reasons
    current_contract, safe, reasons = _sampling_contract(
        **common, chunks=3, reroll_from_chunk=3, last_frame_hash=""
    )
    assert safe, reasons
    stored = _persist_contract_prefix(tmp_path, stored_contract, count=2)

    controller, entries, records = _load_compatible_prefix(
        tmp_path, stored, current_contract
    )

    assert len(entries) == len(records) == 2
    assert not controller.notes


def test_i2va_two_to_three_reuses_legacy_none_final_chunk(tmp_path):
    model, clip, video_vae, sampler = _Model(), _Clip(), _VideoVAE(), _Sampler()
    common = {
        "model": model,
        "clip": clip,
        "video_vae": video_vae,
        "sampler": sampler,
    }
    canonical_stored, safe, reasons = _sampling_contract(
        **common, chunks=2, reroll_from_chunk=0, last_frame_hash=""
    )
    assert safe, reasons
    legacy_stored = _legacy_none_final_contract(canonical_stored)
    current_contract, safe, reasons = _sampling_contract(
        **common, chunks=3, reroll_from_chunk=3, last_frame_hash=""
    )
    assert safe, reasons
    stored = _persist_contract_prefix(tmp_path, legacy_stored, count=2)

    controller, entries, records = _load_compatible_prefix(
        tmp_path, stored, current_contract
    )

    assert len(entries) == len(records) == 2
    assert controller.notes == [
        "stored chunk 2 reused through V3.6.1 absent Last Frame compatibility"
    ]


def test_legacy_none_cache_exact_resume_reuses_every_chunk(tmp_path):
    model, clip, video_vae, sampler = _Model(), _Clip(), _VideoVAE(), _Sampler()
    common = {
        "model": model,
        "clip": clip,
        "video_vae": video_vae,
        "sampler": sampler,
    }
    canonical, safe, reasons = _sampling_contract(
        **common, chunks=2, reroll_from_chunk=0, last_frame_hash=""
    )
    assert safe, reasons
    legacy = _legacy_none_final_contract(canonical)
    current, safe, reasons = _sampling_contract(
        **common, chunks=2, reroll_from_chunk=0, last_frame_hash=""
    )
    assert safe, reasons
    stored = _persist_contract_prefix(tmp_path, legacy, count=2)

    _, entries, records = _load_compatible_prefix(tmp_path, stored, current)

    assert len(entries) == len(records) == 2


def test_real_last_frame_two_to_three_invalidates_old_final_chunk(tmp_path):
    model, clip, video_vae, sampler = _Model(), _Clip(), _VideoVAE(), _Sampler()
    common = {
        "model": model,
        "clip": clip,
        "video_vae": video_vae,
        "sampler": sampler,
        "conditioning_mode": "fl2va",
        "last_frame_hash": "b" * 64,
    }
    stored_contract, safe, reasons = _sampling_contract(
        **common, chunks=2, reroll_from_chunk=0
    )
    assert safe, reasons
    current_contract, safe, reasons = _sampling_contract(
        **common, chunks=3, reroll_from_chunk=3
    )
    assert safe, reasons
    stored = _persist_contract_prefix(tmp_path, stored_contract, count=2)

    _, entries, records = _load_compatible_prefix(tmp_path, stored, current_contract)

    assert len(entries) == len(records) == 1


def test_absent_last_frame_compatibility_rejects_any_other_chunk_difference(tmp_path):
    model, clip, video_vae, sampler = _Model(), _Clip(), _VideoVAE(), _Sampler()
    common = {
        "model": model,
        "clip": clip,
        "video_vae": video_vae,
        "sampler": sampler,
    }
    canonical, safe, reasons = _sampling_contract(
        **common, chunks=2, reroll_from_chunk=0, last_frame_hash=""
    )
    assert safe, reasons
    legacy = _legacy_none_final_contract(canonical)
    legacy["chunk_contracts"][1]["prompt_hash"] = "f" * 64
    legacy["chunk_contract_hashes"][1] = _hash(legacy["chunk_contracts"][1])
    current, safe, reasons = _sampling_contract(
        **common, chunks=3, reroll_from_chunk=3, last_frame_hash=""
    )
    assert safe, reasons
    stored = _persist_contract_prefix(tmp_path, legacy, count=2)

    _, entries, records = _load_compatible_prefix(tmp_path, stored, current)

    assert len(entries) == len(records) == 1


def test_mixed_timeline_normalization_separates_run_storage_revision():
    script = "[Chunk 1]\nA\n[Chunk 2]\nB\n---\nC"
    normalized = make_prompt_plan(
        mode="Auto",
        script=script,
        chunks=3,
        chunk_seconds=5,
    )
    legacy_hashes = [prompt_hash("A"), prompt_hash("B\n---\nC"), prompt_hash("B\n---\nC")]

    legacy_contract, legacy_safe, legacy_reasons = _sampling_contract(prompt_hashes=legacy_hashes)
    normalized_contract, normalized_safe, normalized_reasons = _sampling_contract(prompt_hashes=normalized["hashes"])

    assert legacy_safe, legacy_reasons
    assert normalized_safe, normalized_reasons
    assert normalized["prompts"] == ["A", "B\nC", "B\nC"]
    assert revision_identity(legacy_contract) != revision_identity(normalized_contract)


def test_reference_audio_revision_separates_changes_and_restores_on_disconnect():
    model = _Model()
    clip = _Clip()
    sampler = _Sampler()
    audio_vae = _AudioVAE()
    common = {
        "model": model,
        "clip": clip,
        "sampler": sampler,
        "conditioning_mode": "t2va",
        "first_frame_hash": "",
    }
    disconnected, safe, reasons = _sampling_contract(
        **common,
        reference_audio_vae=audio_vae,
    )
    assert safe, reasons
    assert "reference_audio" not in disconnected["global"]
    assert "reference_audio_vae" not in disconnected["global"]

    first_contract = {
        "reference_audio_contract_version": 1,
        "source_sha256": "a" * 64,
        "resolved_vae_sample_rate": 32000,
    }
    first, safe, reasons = _sampling_contract(
        **common,
        reference_audio_contract=first_contract,
        reference_audio_vae=audio_vae,
    )
    assert safe, reasons
    assert first["global"]["reference_audio"] == first_contract
    assert "reference_audio_vae" in first["global"]

    changed_contract = dict(first_contract, source_sha256="b" * 64)
    changed, safe, reasons = _sampling_contract(
        **common,
        reference_audio_contract=changed_contract,
        reference_audio_vae=audio_vae,
    )
    assert safe, reasons
    restored, safe, reasons = _sampling_contract(
        **common,
        reference_audio_vae=audio_vae,
    )
    assert safe, reasons

    assert revision_identity(disconnected) != revision_identity(first)
    assert revision_identity(first) != revision_identity(changed)
    assert revision_identity(restored) == revision_identity(disconnected)


def test_terminal_seed_v2_revision_is_scoped_and_distinct():
    old_contract, old_safe, old_reasons = _sampling_contract(
        conditioning_mode="fl2va",
        first_frame_hash="a" * 64,
        last_frame_hash="b" * 64,
    )
    new_contract, new_safe, new_reasons = _sampling_contract(
        conditioning_mode="fl2va",
        first_frame_hash="a" * 64,
        last_frame_hash="b" * 64,
        execution_semantics={
            "flf_execution": "terminal_merged_10s_seed_v2",
            "terminal_seed_policy": "physical_window_seed_v2",
        },
    )
    assert old_safe, old_reasons
    assert new_safe, new_reasons
    assert "execution_semantics" not in old_contract["global"]
    assert new_contract["global"]["execution_semantics"] == {
        "flf_execution": "terminal_merged_10s_seed_v2",
        "terminal_seed_policy": "physical_window_seed_v2",
    }
    assert revision_identity(old_contract) != revision_identity(new_contract)


def test_nondefault_continuation_transport_scopes_revision_identity():
    common = {
        "model": _Model(),
        "clip": _Clip(),
        "video_vae": _VideoVAE(),
        "sampler": _Sampler(),
    }
    default_contract, default_safe, default_reasons = _sampling_contract(**common)
    explicit_reference, reference_safe, reference_reasons = _sampling_contract(
        **common,
        execution_semantics=None,
    )
    masked_contract, masked_safe, masked_reasons = _sampling_contract(
        **common,
        execution_semantics={
            "continuation_transport": "masked_av_prefix_22_v1",
        },
    )

    assert default_safe, default_reasons
    assert reference_safe, reference_reasons
    assert masked_safe, masked_reasons
    assert "execution_semantics" not in default_contract["global"]
    assert revision_identity(default_contract) == revision_identity(explicit_reference)
    assert masked_contract["global"]["execution_semantics"] == {
        "continuation_transport": "masked_av_prefix_22_v1",
    }
    assert revision_identity(masked_contract) != revision_identity(default_contract)


def test_run_storage_resume_session_preserves_execution_semantics():
    contract = {
        "global": {
            "execution_semantics": {
                "flf_execution": "terminal_merged_10s_seed_v2",
                "terminal_seed_policy": "physical_window_seed_v2",
                "continuation_transport": "masked_av_prefix_22_v1",
            }
        }
    }
    settings = _resume_session_settings(
        contract=contract,
        revision_id="revision-a",
        first_frame_hash="first-a",
        last_frame_hash="last-a",
    )

    assert settings == {
        "run_storage_validated_prefix": True,
        "revision_id": "revision-a",
        "first_frame_hash": "first-a",
        "last_frame_hash": "last-a",
        "flf_execution": "terminal_merged_10s_seed_v2",
        "terminal_seed_policy": "physical_window_seed_v2",
        "continuation_transport": "masked_av_prefix_22_v1",
    }


def test_terminal_seed_v2_revision_identity_is_deterministic():
    semantics = {
        "flf_execution": "terminal_merged_10s_seed_v2",
        "terminal_seed_policy": "physical_window_seed_v2",
    }
    model = _Model()
    clip = _Clip()
    video_vae = _VideoVAE()
    sampler = _Sampler()
    first, first_safe, first_reasons = _sampling_contract(
        model=model,
        clip=clip,
        video_vae=video_vae,
        sampler=sampler,
        conditioning_mode="fl2va",
        first_frame_hash="a" * 64,
        last_frame_hash="b" * 64,
        execution_semantics=semantics,
    )
    second, second_safe, second_reasons = _sampling_contract(
        model=model,
        clip=clip,
        video_vae=video_vae,
        sampler=sampler,
        conditioning_mode="fl2va",
        first_frame_hash="a" * 64,
        last_frame_hash="b" * 64,
        execution_semantics=semantics,
    )
    assert first_safe, first_reasons
    assert second_safe, second_reasons
    assert revision_identity(first) == revision_identity(second)


def test_v322_golden_reference_contract_preserves_revision_identity():
    model = _Model()
    clip = _Clip()
    video_vae = _VideoVAE()
    sampler = _Sampler()

    no_reference, safe, reasons = _sampling_contract(
        model=model,
        clip=clip,
        video_vae=video_vae,
        sampler=sampler,
        conditioning_mode="t2va",
        first_frame_hash="",
        reference_contract=None,
    )
    assert safe, reasons
    assert "reference" not in no_reference["global"]

    for count in (1, 2):
        hashes = tuple(str(index) * 64 for index in range(1, count + 1))
        expected_reference = {
            "reference_contract_version": 1,
            "count": count,
            "size_mode": REFERENCE_SIZE_MATCH_OUTPUT,
            "image_hashes": list(hashes),
            "combined_hash": "a" * 64,
        }
        actual_reference = ReferenceAssets(
            images=tuple(torch.zeros((1, 32, 32, 3)) for _ in range(count)),
            latents=tuple(None for _ in range(count)),
            image_hashes=hashes,
            combined_hash="a" * 64,
            size_mode=REFERENCE_SIZE_MATCH_OUTPUT,
        ).contract
        expected, expected_safe, expected_reasons = _sampling_contract(
            model=model,
            clip=clip,
            video_vae=video_vae,
            sampler=sampler,
            conditioning_mode="reference",
            first_frame_hash="",
            reference_contract=expected_reference,
        )
        actual, actual_safe, actual_reasons = _sampling_contract(
            model=model,
            clip=clip,
            video_vae=video_vae,
            sampler=sampler,
            conditioning_mode="reference",
            first_frame_hash="",
            reference_contract=actual_reference,
        )
        assert expected_safe, expected_reasons
        assert actual_safe, actual_reasons
        assert actual == expected
        assert revision_identity(actual) == revision_identity(expected)


def test_clip_and_required_video_vae_are_part_of_sampling_contract():
    clip = _Clip()
    vae = _VideoVAE()
    first, safe, reasons = _sampling_contract(clip=clip, video_vae=vae)
    assert safe, reasons

    with torch.no_grad():
        clip.cond_stage_model.weight.add_(1)
    changed_clip, safe, reasons = _sampling_contract(clip=clip, video_vae=vae)
    assert safe, reasons
    assert revision_identity(first) != revision_identity(changed_clip)

    with torch.no_grad():
        vae.first_stage_model.weight.add_(1)
    changed_vae, safe, reasons = _sampling_contract(clip=clip, video_vae=vae)
    assert safe, reasons
    assert revision_identity(changed_clip) != revision_identity(changed_vae)


def test_t2va_contract_omits_video_vae_signature():
    model = _Model()
    clip = _Clip()
    vae = _VideoVAE()
    sampler = _Sampler()
    first, safe, reasons = _sampling_contract(
        model=model,
        clip=clip,
        video_vae=vae,
        sampler=sampler,
        conditioning_mode="t2va",
        first_frame_hash="",
    )
    assert safe, reasons
    assert first["global"]["conditioning_mode"] == "t2va"
    assert "video_vae" not in first["global"]
    assert "first_frame_hash" not in first["global"]

    with torch.no_grad():
        vae.first_stage_model.weight.add_(1)
    changed, safe, reasons = _sampling_contract(
        model=model,
        clip=clip,
        video_vae=vae,
        sampler=sampler,
        conditioning_mode="t2va",
        first_frame_hash="",
    )
    assert safe, reasons
    assert revision_identity(first) == revision_identity(changed)


def test_conditioning_mode_change_invalidates_all_chunk_contracts():
    i2va, safe, reasons = _sampling_contract()
    assert safe, reasons
    t2va, safe, reasons = _sampling_contract(
        conditioning_mode="t2va",
        first_frame_hash="",
    )
    assert safe, reasons
    assert i2va["chunk_contract_hashes"] != t2va["chunk_contract_hashes"]
    assert all(
        left != right
        for left, right in zip(
            i2va["chunk_contract_hashes"], t2va["chunk_contract_hashes"]
        )
    )


def test_unobservable_clip_disables_resume_but_preserves_contract():
    clip = _Clip()
    clip.tokenizer = None
    contract, safe, reasons = _sampling_contract(clip=clip)
    assert not safe
    assert contract["global"]["clip"]
    assert any("CLIP/Qwen" in reason for reason in reasons)


def _write_nonce_manifest(root, name, contract, status):
    target = root / name
    target.mkdir(parents=True)
    (target / "manifest.json").write_text(
        json.dumps(
            {
                "run_storage_schema_version": 1,
                "status": status,
                "updated_utc": "2026-08-13T00:00:00+00:00",
                "contract": contract,
                "nonce_lifecycle": contract["nonce_lifecycle"],
            }
        ),
        encoding="utf-8",
    )


def test_auto_nonce_resumes_interrupted_revision(tmp_path):
    controller, _ = _controller(tmp_path)
    draft, safe, reasons = _sampling_contract()
    assert safe, reasons
    interrupted = _apply_nonce_contract(
        draft, requested_nonce=0, effective_nonce=2
    )
    _write_nonce_manifest(
        controller.revisions_root, "interrupted", interrupted, "interrupted"
    )

    nonce, decision = controller._resolve_effective_nonce(
        draft, requested_nonce=0, resume_safe=True
    )
    assert (nonce, decision) == (2, "resume_interrupted")


def test_auto_nonce_increments_only_after_completed_revision(tmp_path):
    controller, _ = _controller(tmp_path)
    draft, safe, reasons = _sampling_contract()
    assert safe, reasons
    completed = _apply_nonce_contract(
        draft, requested_nonce=0, effective_nonce=2
    )
    _write_nonce_manifest(
        controller.revisions_root, "completed", completed, "complete"
    )

    nonce, decision = controller._resolve_effective_nonce(
        draft, requested_nonce=0, resume_safe=True
    )
    assert (nonce, decision) == (3, "new_revision")


def test_explicit_nonce_is_never_auto_incremented(tmp_path):
    controller, _ = _controller(tmp_path)
    draft, safe, reasons = _sampling_contract(reroll_nonce=7)
    assert safe, reasons

    nonce, decision = controller._resolve_effective_nonce(
        draft, requested_nonce=7, resume_safe=True
    )
    assert (nonce, decision) == (7, "explicit")


def _prompt_graph(model_name="minimax_h3_fl2va.safetensors"):
    return {
        "10": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": model_name, "weight_dtype": "default"},
        },
        "11": {
            "class_type": "PathchSageAttentionKJ",
            "inputs": {"model": ["10", 0], "sage_attention": "auto"},
        },
        "12": {
            "class_type": "SpectrumApplyMiniMaxH3",
            "inputs": {"model": ["11", 0], "enabled": True, "warmup_steps": 1},
        },
        "20": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": "qwen3vl_h3.safetensors", "type": "minimax_h3"},
        },
        "30": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"},
        },
        "42": {
            "class_type": "H3ContinuumSamplerProduction",
            "inputs": {"model": ["12", 0], "clip": ["20", 0], "video_vae": ["30", 0], "sampler": ["40", 0]},
        },
        "40": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
    }


def test_upstream_graph_fingerprint_tracks_loader_and_patch_order():
    graph, safe, reasons = build_upstream_graph_contract(
        _prompt_graph(), "42", require_video_vae=True
    )
    assert safe, reasons
    changed, changed_safe, changed_reasons = build_upstream_graph_contract(
        _prompt_graph("minimax_h3_ref2va.safetensors"),
        "42",
        require_video_vae=True,
    )
    assert changed_safe, changed_reasons
    assert graph["sha256"] != changed["sha256"]
    model_route = graph["routes"]["model"]["node"]
    assert model_route["class_type"] == "SpectrumApplyMiniMaxH3"
    assert model_route["inputs"]["model"]["node"]["class_type"] == "PathchSageAttentionKJ"


def test_sampling_contract_combines_graph_and_runtime_weight_probe():
    graph, graph_safe, graph_reasons = build_upstream_graph_contract(
        _prompt_graph(), "42", require_video_vae=True
    )
    model = _Model()
    first, safe, reasons = _sampling_contract(
        model=model,
        upstream_graph_contract=graph,
        upstream_graph_safe=graph_safe,
        upstream_graph_reasons=graph_reasons,
    )
    assert safe, reasons
    assert "runtime" in first["global"]["model"]
    assert "graph_route" in first["global"]["model"]
    with torch.no_grad():
        model.model.diffusion_model.weight.add_(1)
    changed, safe, reasons = _sampling_contract(
        model=model,
        upstream_graph_contract=graph,
        upstream_graph_safe=graph_safe,
        upstream_graph_reasons=graph_reasons,
    )
    assert safe, reasons
    assert revision_identity(first) != revision_identity(changed)


def test_official_h3_sigma_shift_is_accepted_in_model_route():
    prompt = _prompt_graph()
    prompt["13"] = {
        "class_type": "MiniMaxH3SigmaShift",
        "inputs": {"model": ["12", 0], "shift": 3.0},
    }
    prompt["42"]["inputs"]["model"] = ["13", 0]
    graph, safe, reasons = build_upstream_graph_contract(
        prompt, "42", require_video_vae=True
    )
    assert safe, reasons
    assert graph["routes"]["model"]["node"]["class_type"] == "MiniMaxH3SigmaShift"


def test_upstream_graph_fingerprint_accepts_runtime_turbo_and_sage_nodes():
    prompt = _prompt_graph()
    prompt["11"] = {
        "class_type": "MiniMaxH3MemoryEfficientSageAttentionPatch",
        "inputs": {"model": ["10", 0]},
    }
    prompt["12"] = {
        "class_type": "Power Lora Loader (rgthree)",
        "inputs": {
            "model": ["11", 0],
            "lora_1": {
                "on": True,
                "lora": "minimax_h3_fl2v_turbo_8step.safetensors",
                "strength": 1.0,
                "strengthTwo": 0.0,
            },
        },
    }
    graph, safe, reasons = build_upstream_graph_contract(
        prompt, "42", require_video_vae=True
    )
    assert safe, reasons
    changed_prompt = copy.deepcopy(prompt)
    changed_prompt["12"]["inputs"]["lora_1"]["strength"] = 0.8
    changed, changed_safe, changed_reasons = build_upstream_graph_contract(
        changed_prompt, "42", require_video_vae=True
    )
    assert changed_safe, changed_reasons
    assert graph["sha256"] != changed["sha256"]
    model_route = graph["routes"]["model"]["node"]
    assert model_route["class_type"] == "Power Lora Loader (rgthree)"
    assert (
        model_route["inputs"]["model"]["node"]["class_type"]
        == "MiniMaxH3MemoryEfficientSageAttentionPatch"
    )


def test_checkpoint_classifier_uses_base_unet_filename():
    prompt = _prompt_graph()
    prompt["10"]["inputs"]["unet_name"] = "minimax_h3_ref2va_pruned_int8.safetensors"
    assert classify_h3_checkpoint(prompt, "42") == CHECKPOINT_REF2VA
    prompt["10"]["inputs"]["unet_name"] = "minimax_h3_fl2va_pruned_int8.safetensors"
    assert classify_h3_checkpoint(prompt, "42") == CHECKPOINT_FL2VA


def test_unknown_upstream_wrapper_does_not_disable_resume():
    prompt = _prompt_graph()
    prompt["12"]["class_type"] = "UnknownExperimentalWrapper"
    _, safe, _reasons = build_upstream_graph_contract(
        prompt, "42", require_video_vae=True
    )
    assert safe


def test_t2va_graph_contract_does_not_require_video_vae_route():
    prompt = _prompt_graph()
    del prompt["42"]["inputs"]["video_vae"]
    graph, safe, reasons = build_upstream_graph_contract(
        prompt, "42", require_video_vae=False
    )
    assert safe, reasons
    assert "video_vae" not in graph["routes"]


def _routed_plan_for_storage(*, last_route="R1", terminal=False, terminal_prompt=None, policy=None):
    count = 4 if terminal else 3
    selectors = {slot: "off" for slot in REFERENCE_SLOT_IDS}
    selectors["R1"] = "1-2" if last_route == "R4" else "all"
    if last_route == "R4":
        selectors["R4"] = "3" if not terminal else "3-4"
    inputs = ReferenceInputSet(
        (torch.full((1, 64, 64, 3), 0.1), None, None,
         torch.full((1, 64, 64, 3), 0.4), *([None] * 5)),
        96, 64, REFERENCE_SIZE_MATCH_OUTPUT,
    )
    runtime = ReferenceRoutingRuntime(
        schedule=compile_reference_routing_schedule(
            total_chunks=count, terminal_merge_enabled=terminal,
            mode="Custom", selectors_by_slot=selectors,
        ),
        inputs=inputs,
    )
    return build_reference_storage_plan(
        runtime=runtime, prompts=["person walks"] * count,
        first_frame_hash="none", last_frame_hash="none",
        terminal_prompt=terminal_prompt,
        terminal_prompt_policy=policy,
    )


def test_routed_contract_keeps_earlier_chunk_hashes_when_only_last_route_changes():
    original = _routed_plan_for_storage()
    changed = _routed_plan_for_storage(last_route="R4")
    model, clip, video_vae, sampler = _Model(), _Clip(), _VideoVAE(), _Sampler()
    old, old_safe, _ = _sampling_contract(
        model=model, clip=clip, video_vae=video_vae, sampler=sampler,
        conditioning_mode="t2va", first_frame_hash="none",
        reference_storage_plan=original, reroll_from_chunk=0,
    )
    new, new_safe, _ = _sampling_contract(
        model=model, clip=clip, video_vae=video_vae, sampler=sampler,
        conditioning_mode="t2va", first_frame_hash="none",
        reference_storage_plan=changed, reroll_from_chunk=0,
    )
    assert old_safe and new_safe
    assert old["global"] == new["global"]
    assert old["global"]["reference_routing_contract_version"] == 1
    assert "video_vae" in old["global"]
    assert old["chunk_contract_hashes"][:2] == new["chunk_contract_hashes"][:2]
    assert old["chunk_contract_hashes"][2] != new["chunk_contract_hashes"][2]
    assert old["nonce_lineage_sha256"] != new["nonce_lineage_sha256"]
    legacy, _, _ = _sampling_contract(conditioning_mode="t2va", first_frame_hash="none")
    assert "reference_group_contracts" not in legacy
    assert "reference_routing_contract_version" not in legacy["global"]


def test_routed_terminal_prompt_policy_does_not_change_earlier_global_or_chunks():
    shared = _routed_plan_for_storage(
        terminal=True, terminal_prompt="shared", policy="shared_prompt_v1",
    )
    timeline = _routed_plan_for_storage(
        terminal=True, terminal_prompt="timeline", policy="paired_timeline_v1",
    )
    semantics = {
        "flf_execution": "terminal_merged_10s_seed_v2",
        "terminal_seed_policy": "physical_group_seed_v2",
        "terminal_prompt_policy": "shared_prompt_v1",
    }
    model, clip, video_vae, sampler = _Model(), _Clip(), _VideoVAE(), _Sampler()
    old, _, _ = _sampling_contract(
        model=model, clip=clip, video_vae=video_vae, sampler=sampler,
        chunks=4, conditioning_mode="t2va", first_frame_hash="none",
        reference_storage_plan=shared, execution_semantics=semantics,
    )
    semantics["terminal_prompt_policy"] = "paired_timeline_v1"
    new, _, _ = _sampling_contract(
        model=model, clip=clip, video_vae=video_vae, sampler=sampler,
        chunks=4, conditioning_mode="t2va", first_frame_hash="none",
        reference_storage_plan=timeline, execution_semantics=semantics,
    )
    assert old["global"] == new["global"]
    assert "terminal_prompt_policy" not in old["global"]["execution_semantics"]
    assert old["chunk_contract_hashes"][:2] == new["chunk_contract_hashes"][:2]
    assert old["chunk_contract_hashes"][2:] != new["chunk_contract_hashes"][2:]


def test_routed_manifest_rejects_corrupt_group_even_with_recomputed_root_hash():
    plan = _routed_plan_for_storage()
    contract, _, _ = _sampling_contract(
        conditioning_mode="t2va", first_frame_hash="none",
        reference_storage_plan=plan, reroll_from_chunk=0,
    )
    broken = copy.deepcopy(contract)
    broken["reference_group_contracts"][1]["descriptor"]["logical_chunks"] = [2, 3]
    revision_id, sha = revision_identity(broken)
    manifest = {
        "contract": broken, "contract_sha256": sha,
        "sampling_revision_id": revision_id,
        "run_storage_schema_version": 3,
    }
    with pytest.raises(RunStorageError, match="Reference group"):
        _manifest_sampling_identity(manifest)


def test_short_raw_and_temp_names_keep_legacy_records_readable(tmp_path):
    controller, hashes = _controller(tmp_path)
    controller.commit_chunk(_entry(0), position=0)
    record = controller.manifest["chunks"][0]
    folder = controller.revision_root / "chunks"
    old_name = f"rev-{controller.revision_id}-txn-{'a' * 32}-chunk-0001.safetensors"
    old_path = folder / old_name
    (folder / record["filename"]).rename(old_path)
    record["filename"] = old_name
    controller._write_manifest()
    original_bytes = old_path.read_bytes()
    resumed, _ = _controller(tmp_path)
    resumed.manifest = json.loads(controller._manifest_path().read_text(encoding="utf-8"))
    entries, records = resumed._valid_prefix(resumed.manifest, hashes)
    assert len(entries) == 1 and records[0]["filename"] == old_name
    resumed.commit_chunk(_entry(1), position=1)
    assert old_path.read_bytes() == original_bytes
    assert resumed.manifest["chunks"][0]["filename"] == old_name
    assert len(resumed.manifest["chunks"][1]["filename"]) <= 61
    assert not list(folder.glob("*.tmp"))


def test_storage_preflight_exercises_real_destination_and_cleans_up(tmp_path):
    controller, _ = _controller(tmp_path)
    controller._write_manifest()
    controller._check_chunk_storage()
    folder = controller.revision_root / "chunks"
    assert list(folder.iterdir()) == []
    assert controller.manifest["chunks"] == []


def test_storage_preflight_reports_failed_path(tmp_path, monkeypatch):
    controller, _ = _controller(tmp_path)
    controller._write_manifest()
    from safetensors import SafetensorError

    def missing_path(*args, **kwargs):
        raise SafetensorError("synthetic path not found (os error 3)")

    monkeypatch.setattr(run_storage_module, "save_file", missing_path)
    with pytest.raises(RunStorageError, match="preflight") as error:
        controller._check_chunk_storage()
    assert "os error 3" in str(error.value)
    assert str(controller.revision_root / "chunks") in str(error.value)
    assert "length=" in str(error.value)
    assert list((controller.revision_root / "chunks").iterdir()) == []
    assert controller.manifest["chunks"] == []


def test_storage_raw_save_reports_failed_destination_preserves_prefix(tmp_path, monkeypatch):
    controller, _ = _controller(tmp_path)
    controller.commit_chunk(_entry(0), position=0)
    original_manifest = controller._manifest_path().read_bytes()
    first = controller.manifest["chunks"][0]
    folder = controller.revision_root / "chunks"
    original = (folder / first["filename"]).read_bytes()
    from safetensors import SafetensorError

    def missing_path(tensors, filename, **kwargs):
        assert len(run_storage_module.Path(filename).name) == 37
        raise SafetensorError("synthetic path not found (os error 3)")

    monkeypatch.setattr(run_storage_module, "save_file", missing_path)
    with pytest.raises(RunStorageError, match="chunk 2 save") as error:
        controller.commit_chunk(_entry(1), position=1)
    assert "os error 3" in str(error.value)
    assert str(folder) in str(error.value)
    assert controller._manifest_path().read_bytes() == original_manifest
    assert (folder / first["filename"]).read_bytes() == original
    assert not list(folder.glob("*.tmp"))



def test_legacy_long_path_boundary_uses_short_real_raw_and_temp_paths(tmp_path, monkeypatch):
    controller, _ = _controller(tmp_path)
    # Model a deep portable/managed install, with a directory length that made
    # the legacy 118-character temporary basename exceed MAX_PATH.
    padding = max(1, 180 - len(str(tmp_path / "revisions" / controller.revision_id / "chunks")) - 1)
    controller.revisions_root = tmp_path / ("x" * padding) / "revisions"
    controller.revision_root = controller.revisions_root / controller.revision_id
    folder = controller.revision_root / "chunks"
    old = folder / (".rev-" + "a" * 16 + "-txn-" + "b" * 32 + "-chunk-0001.safetensors." + "c" * 32 + ".tmp")
    assert len(str(old)) >= 260
    observed = []
    real = run_storage_module.save_file

    def reject_legacy_length(tensors, filename, **kwargs):
        assert len(str(filename)) < 260
        observed.append(len(str(filename)))
        return real(tensors, filename, **kwargs)

    monkeypatch.setattr(run_storage_module, "save_file", reject_legacy_length)
    controller._write_manifest()
    controller._check_chunk_storage()
    controller.commit_chunk(_entry(0), position=0)
    assert len(observed) == 2
    record = controller.manifest["chunks"][0]
    assert len(str(folder / record["filename"])) < 260
    assert controller._load_entry(record, "same fixed prompt")["seed"] == 100
    assert not list(folder.glob("*.tmp"))



@pytest.mark.parametrize("stage", ["rename", "reopen"])
def test_storage_second_chunk_rename_or_reopen_failure_preserves_previous_raw(tmp_path, monkeypatch, stage):
    controller, _ = _controller(tmp_path)
    controller.commit_chunk(_entry(0), position=0)
    original_manifest = controller._manifest_path().read_bytes()
    first = controller.manifest["chunks"][0]
    folder = controller.revision_root / "chunks"
    original = (folder / first["filename"]).read_bytes()
    from safetensors import SafetensorError

    real_replace = run_storage_module.os.replace
    real_open = run_storage_module.safe_open

    def fail_replace(src, dst):
        if str(dst).endswith("chunk-0002.safetensors"):
            raise FileNotFoundError(3, "synthetic missing destination")
        return real_replace(src, dst)

    def fail_open(filename, *args, **kwargs):
        if str(filename).endswith("chunk-0002.safetensors"):
            raise SafetensorError("synthetic reopen (os error 3)")
        return real_open(filename, *args, **kwargs)

    if stage == "rename":
        monkeypatch.setattr(run_storage_module.os, "replace", fail_replace)
    else:
        monkeypatch.setattr(run_storage_module, "safe_open", fail_open)
    with pytest.raises(RunStorageError, match="chunk 2") as error:
        controller.commit_chunk(_entry(1), position=1)
    assert "length=" in str(error.value)
    assert controller._manifest_path().read_bytes() == original_manifest
    assert (folder / first["filename"]).read_bytes() == original
    assert controller._load_entry(first, "same fixed prompt")["seed"] == 100
    assert not list(folder.glob("*.tmp"))
