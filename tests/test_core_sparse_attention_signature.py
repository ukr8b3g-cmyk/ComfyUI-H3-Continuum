from __future__ import annotations

import importlib
import importlib.util
import os
import sys

import pytest
import torch

from ComfyUI_H3_Continuum_Join import run_storage as storage


class _Attn(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.to_gate_compress = None
        self.qkv = torch.nn.Linear(2, 2)


class _Block(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.attn = _Attn()


class _H3(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.blocks = torch.nn.ModuleList([_Block(), _Block()])


class _Generic(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.proj = torch.nn.Linear(2, 2)


class _Sampling:
    def percent_to_sigma(self, percent):
        return 1.0 - percent


class _Base(torch.nn.Module):
    def __init__(self, inner):
        super().__init__()
        self.diffusion_model = inner
        self.model_sampling = _Sampling()


def _load_like_core(monkeypatch):
    # nodes.load_custom_node names a comfy_extras file module by its path without ".py".
    path = importlib.import_module("comfy_extras").__path__[0] + os.sep + "nodes_sparse_attention.py"
    name = os.path.splitext(path)[0]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(params=["core_loader", "package"])
def sparse(request, require_comfy_core, monkeypatch):
    import comfy.model_patcher as patcher
    if request.param == "core_loader":
        sparse = _load_like_core(monkeypatch)
    else:
        sparse = importlib.import_module("comfy_extras.nodes_sparse_attention")
    monkeypatch.setattr(sparse, "MiniMaxH3Model", _H3)
    torch.manual_seed(7)
    patchers = {}

    def make(inner=None):
        inner = _H3() if inner is None else inner
        if id(inner) not in patchers:
            patchers[id(inner)] = patcher.ModelPatcher(_Base(inner), torch.device("cpu"), torch.device("cpu"))
        return patchers[id(inner)]

    def apply(model, selection=None, **kwargs):
        selection = selection or {"selection": "spark-attn", "keep_percent": 20.0}
        return sparse.BlockSparseAttention.execute(model, selection, 0.0, 1.0, **kwargs).result[0]

    return sparse, patcher, make, apply


def cell(function, name):
    return function.__closure__[function.__code__.co_freevars.index(name)].cell_contents


def observe(model):
    descriptor, safe = storage._model_signature(model, "fixture")
    return storage._hash(descriptor), safe, descriptor


def test_h3_sparse_attention_is_reusable_and_stable(sparse):
    _, _, make, apply = sparse
    base = make()
    first, safe, descriptor = observe(apply(base))
    assert safe
    again, again_safe, _ = observe(apply(base))
    assert (again, again_safe) == (first, True)
    dit = descriptor["model_options"]["transformer_options"]["patches_replace"]["dit"]
    assert dit["('double_block', 1)"]["adapter"] == "core_sparse_attention_v1"
    assert dit["('double_block', 1)"]["callable"] == "make_h3_block_patch.<locals>.block_patch"
    assert dit["('double_block', 1)"]["closure"]["block"] == {"module": "blocks.1"}


def test_runtime_statistics_and_logging_do_not_change_identity(sparse):
    _, _, make, apply = sparse
    model = apply(make(), verbose=True)
    before, _, _ = observe(model)
    patch = cell(model.model_options["transformer_options"]["optimized_attention_override"], "patch")
    patch.pooled[(0, 64)] = (torch.ones(2), torch.ones(2))
    patch._logged.add("dense")
    patch.installed.add(lambda: None)
    after, safe, _ = observe(model)
    assert (after, safe) == (before, True)


def test_sparse_settings_change_identity(sparse):
    _, _, make, apply = sparse
    base = make()
    reference, _, _ = observe(apply(base))
    assert observe(apply(base, {"selection": "spark-attn", "keep_percent": 30.0}))[0] != reference
    assert observe(apply(base, {"selection": "sol-attn", "tau": 1.3}))[0] != reference
    assert observe(apply(base, dense_blocks="0"))[0] != reference
    assert observe(apply(base, sink_conditioning="off"))[0] != reference


def test_generic_chunked_override_and_core_backend_fallback(sparse, monkeypatch):
    import comfy.ldm.modules.attention as attention
    _, patcher, make, apply = sparse
    base = make(_Generic()).clone()
    patcher.ModelPatcher.set_model_optimized_attention(base, attention.REGISTERED_ATTENTION_FUNCTIONS["pytorch"])
    _, safe, descriptor = observe(apply(base))
    assert safe
    options = descriptor["model_options"]["transformer_options"]
    assert options["chunked_attention_override"]["adapter"] == "core_sparse_attention_v1"
    previous = options["optimized_attention_override"]["closure"]["previous"]
    assert previous["backend"] == "pytorch"


def test_foreign_block_and_unknown_setting_are_not_reusable(sparse):
    _, _, make, apply = sparse
    model = apply(make())
    transformer = model.model_options["transformer_options"]
    original = transformer["patches_replace"]["dit"][("double_block", 0)]
    foreign = sparse[0].make_h3_block_patch(_Block(), 0, cell(original, "patch"))
    transformer["patches_replace"]["dit"][("double_block", 0)] = foreign
    assert observe(model)[1] is False
    transformer["patches_replace"]["dit"][("double_block", 0)] = original
    cell(original, "patch").new_setting = 1
    assert observe(model)[1] is False


def test_no_sparse_options_keep_ordinary_observer():
    options = {"transformer_options": {"patches_replace": {"dit": {("double_block", 0): len}}}}
    observed = storage.observe_sparse_attention_options(options, storage._observe_model_options, storage._observe_attention_override, None)
    assert observed == storage._observe_model_options(options)
