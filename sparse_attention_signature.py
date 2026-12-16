"""Finite identity for Core Model Sparse Attention (BlockSparseAttention).

Its closures hold the model's own blocks and per-run statistics. Only the fixed
settings, the owning block paths and the loaded Core source enter the identity.
Other callables keep the ordinary observer. Never imports Core or runs a kernel.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import sys
from pathlib import Path

import torch

SETTINGS = ("tau", "topk_ratio", "extra_tokens", "vsa", "spark_attn", "sigma_start", "sigma_end",
            "min_tokens", "dense_blocks", "sink_conditioning")
# Logging and statistics the provider resets on ON_CLEANUP; never part of the result identity.
RUNTIME = frozenset(("verbose", "installed", "pooled", "plans", "plan_rope", "_logged"))


def _sparse_module(value):
    # Core loads comfy_extras by file path, so the module name is that path, not a package name.
    module = sys.modules.get(getattr(value, "__module__", None) or "")
    path = Path(getattr(module, "__file__", None) or "")
    if (callable(value) and path.name == "nodes_sparse_attention.py" and path.parent.name == "comfy_extras"
            and getattr(value, "__globals__", None) is vars(module)):
        return module
    return None


def _settings(patch, module):
    if type(patch) is not module.SparseAttnPatch or set(vars(patch)) != set(SETTINGS) | RUNTIME:
        raise ValueError("unsupported SparseAttnPatch structure")
    settings = {name: getattr(patch, name) for name in SETTINGS}
    if type(settings["dense_blocks"]) is not set or any(type(i) is not int for i in settings["dense_blocks"]):
        raise ValueError("unsupported dense_blocks value")
    settings["dense_blocks"] = sorted(settings["dense_blocks"])
    if any(type(v) not in (bool, int, float, str) for k, v in settings.items() if k != "dense_blocks"):
        raise ValueError("unsupported SparseAttnPatch setting")
    return settings


def _function(function, module, module_paths, observe_previous):
    if function.__code__.co_filename != module.__file__:
        raise ValueError("unsupported sparse attention callable")
    cells = dict(zip(function.__code__.co_freevars, (c.cell_contents for c in function.__closure__ or ())))
    closure, safe = {}, True
    for name, value in sorted(cells.items()):
        if name == "previous":
            closure[name], item_safe = (None, True) if value is None else observe_previous(value)
            safe = safe and item_safe
        elif isinstance(value, module.SparseAttnPatch):
            closure[name] = _settings(value, module)
        elif isinstance(value, torch.nn.Module):
            path = module_paths.get(id(value))
            if path is None:
                raise ValueError("sparse attention block is not owned by this model")
            closure[name] = {"module": path}
        elif _sparse_module(value) is module:
            closure[name], item_safe = _function(value, module, module_paths, observe_previous)
            safe = safe and item_safe
        elif value is None or type(value) in (bool, int, float, str):
            closure[name] = value
        else:
            raise ValueError("unsupported sparse attention closure value")
    return {"callable": function.__qualname__, "closure": closure}, safe


def observe_sparse_attention_options(options, observe, observe_previous, diffusion_model):
    """Observe model_options; the no-sparse path is exactly ``observe(options)``."""
    transformer = options.get("transformer_options")
    if not isinstance(transformer, dict):
        return observe(options)
    dit = (transformer.get("patches_replace") or {}).get("dit")
    dit = dit if isinstance(dit, dict) else {}
    slots = [(key,) for key in ("optimized_attention_override", "chunked_attention_override") if _sparse_module(transformer.get(key))]
    slots += [("patches_replace", "dit", key) for key, value in dit.items() if _sparse_module(value)]
    if not slots:
        return observe(options)
    # Placeholders on a local copy; the remaining options keep the ordinary observer. Never mutate MODEL.
    copied = dict(options)
    copied["transformer_options"] = dict(transformer)
    if dit:
        copied["transformer_options"]["patches_replace"] = dict(transformer["patches_replace"])
        copied["transformer_options"]["patches_replace"]["dit"] = dict(dit)
    for slot in slots:
        parent = copied["transformer_options"]
        for key in slot[:-1]:
            parent = parent[key]
        parent[slot[-1]] = None
    observed, safe = observe(copied)
    try:
        kitchen = importlib.metadata.version("comfy-kitchen")
        module_paths = {id(m): name for name, m in diffusion_model.named_modules()} if isinstance(diffusion_model, torch.nn.Module) else {}
        for slot in slots:
            parent = transformer
            for key in slot[:-1]:
                parent = parent[key]
            module = _sparse_module(parent[slot[-1]])
            descriptor, item_safe = _function(parent[slot[-1]], module, module_paths, observe_previous)
            target = observed["transformer_options"]
            for key in slot[:-1]:
                target = target[key]
            target[str(slot[-1])] = {
                "adapter": "core_sparse_attention_v1", "comfy_kitchen": kitchen,
                "source_sha256": hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(), **descriptor,
            }
            safe = safe and item_safe
    except (AttributeError, KeyError, TypeError, ValueError, OSError, importlib.metadata.PackageNotFoundError) as exc:
        observed["sparse_attention_unsupported"] = str(exc)
        return observed, False
    return observed, safe
