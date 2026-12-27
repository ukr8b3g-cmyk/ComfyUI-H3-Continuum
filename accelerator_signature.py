"""Optional MiniMax H3 Accelerator audit. Never import or run a provider here."""
from __future__ import annotations

import ast
from collections import OrderedDict
from contextlib import nullcontext
from pathlib import Path
import sys

from .preview_override_signature import _check_function, _compiled, _source

# skolastick/ComfyUI-MiniMaxH3-Accelerator 1.1.0, 9ced63c0434f.
# Match both files even when only one of the two optimizations is effective.
_MAIN = "bddaf2ef4e0f21ce9972a0c737ca13f25062145ecf56d56b4eec0d0659606ca0"
_CACHE = "1bf53213724f895eb5a55bc956888631c0a5a126d93de37e63f8700a62a54339"
_REF = "h3_ref_kv_cache"
_RES = "residual_forecast_cache"
_KEYS = (_REF, _RES)
_WRAPPERS = {
    _REF: {"outer_sample": "_ref_kv_outer_wrapper", "diffusion_model": "_ref_kv_diff_wrapper"},
    _RES: {"outer_sample": "_res_outer_wrapper", "calc_cond_batch": "_res_calc_cond_wrapper",
           "diffusion_model": "_res_diff_wrapper"},
}
ACCELERATOR_REASON = "MiniMax H3 Accelerator implementation or configuration could not be verified"


def _require(ok):
    if not ok:
        raise ValueError(ACCELERATOR_REASON)


def _default(node):
    if isinstance(node, ast.Name):
        return {"DEFAULT_REF_CACHE_MODE": "all_refs", "MAX_CACHE_GIB": 16,
                "DEFAULT_MIN_REF_TOKENS": 448, "_BALANCED": "Balanced"}[node.id]
    return ast.literal_eval(node)


def _audit_module(module, digest, states):
    # Only cache the parsed reference source. Recheck live objects every time,
    # including the methods called indirectly from the registered wrappers.
    codes, functions, classes = _compiled(_source(module.__file__, digest))
    ns = vars(module)
    _require(ns["OrderedDict"] is OrderedDict and ns["torch"] is sys.modules["torch"])
    _require(ns["comfy"] is sys.modules["comfy"] and ns["nullcontext"] is nullcontext)
    prefetch = sys.modules.get("comfy.model_prefetch")
    _require(ns["_pause_malloc_graph"] is getattr(prefetch, "pause_malloc_graph", nullcontext))
    for name, node in functions.items():
        _check_function(ns[name], node, codes[name], ns, literal=_default)
    for name in states:
        cls = ns[name]
        _require(type(cls) is type and cls.__module__ == module.__name__
                 and cls.__bases__ == (object,) and cls.__name__ == name)
        methods = {n.name: n for n in classes[name].body if isinstance(n, ast.FunctionDef)}
        _require(not (vars(cls).keys() - methods.keys() - {
            "__module__", "__doc__", "__dict__", "__weakref__", "__firstlineno__", "__static_attributes__"}))
        for attr, node in methods.items():
            fn = vars(cls)[attr]
            if attr == "host_bytes":
                _require(type(fn) is property and fn.fset is None and fn.fdel is None)
                fn = fn.fget
            _check_function(fn, node, codes[name + "." + attr], ns, literal=_default)
    execute = classes.get("MiniMaxH3Accelerator")
    if execute is not None:
        method = next(n for n in execute.body if getattr(n, "name", None) == "execute")
        fn = vars(ns[execute.name])["execute"]
        _require(type(fn) is classmethod)
        _check_function(fn.__func__, method, codes[execute.name + ".execute"], ns, literal=_default)
    return classes


def _check_state(state, module, classes, name):
    _require(type(state) is vars(module)[name])
    # Both pristine states initialize their full attribute set here. An added
    # runtime field needs a review even if the generic observer can encode it.
    expected = {n.attr for fn in classes[name].body if getattr(fn, "name", "") in ("__init__", "reset")
                for n in ast.walk(fn) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)
                and isinstance(n.value, ast.Name) and n.value.id == "self"}
    _require(vars(state).keys() == expected)


def _audit(transformer, wrappers, blocks):
    ref, res = (transformer.get(key) for key in _KEYS)
    main_name = (type(res).__module__ if res is not None
                 else type(ref).__module__.removesuffix(".ref_kv_cache"))
    main = sys.modules[main_name]
    cache = sys.modules[main_name + ".ref_kv_cache"]
    _require(Path(main.__file__).resolve().with_name("ref_kv_cache.py") == Path(cache.__file__).resolve())
    forecast_classes = _audit_module(main, _MAIN, ("_WindowSlot", "ResidualForecastState"))
    cache_classes = _audit_module(cache, _CACHE, ("_InputBranch", "RefKVCacheState", "_RefKVBlockPatch"))
    _require(main.attach_ref_kv_cache is cache.attach_ref_kv_cache and main._MAX_WINDOW_SLOTS == 16)
    _require((main._BALANCED, main._MAX_SPEED, main._REFERENCE_ONLY) == main._PRESETS
             == ("Balanced", "Max Speed", "Reference Cache Only"))
    _require((cache._ROTATION_GROUP, cache._SLOTS, cache._MAX_BRANCHES, cache.MAX_CACHE_GIB,
              cache._HOST_RESERVE, cache.DEFAULT_MIN_REF_TOKENS, cache.DEFAULT_REF_CACHE_MODE)
             == (256, 2, 4, 16, 4 << 30, 448, "all_refs"))
    _require(cache._VISUAL_KINDS == {"ref_img", "cond"}
             and cache._REF_KINDS_ALL == {"ref_img", "ref_audio", "cond", "cond_audio"}
             and cache._REF_KINDS_NO_GUIDES == {"ref_img", "ref_audio"})
    _require(cache._comfy_attn is sys.modules["comfy.ldm.modules.attention"])
    _require(cache._RowSpan.__module__ == cache.__name__ and cache._RowSpan._fields == (
        "start", "end", "byte_start", "byte_end", "kind", "int4"))
    _require(ref is not None or res is not None)
    for key, module in ((_REF, cache), (_RES, main)):
        present = key in transformer
        actual = {group for group, table in wrappers.items() if key in table}
        _require(actual == (set(_WRAPPERS[key]) if present else set()))
        for group in actual:
            items = wrappers[group][key]
            _require(type(items) is list and len(items) == 1
                     and items[0] is vars(module)[_WRAPPERS[key][group]])
    preset = "Reference Cache Only"
    if _RES in transformer:
        _check_state(res, main, forecast_classes, "ResidualForecastState")
        preset = res.preset_mode
        _require(preset in ("Balanced", "Max Speed"))
        _require((res.reuse_threshold, res.start_percent, res.end_percent, res.diff_beta,
                  res.max_consec_skips, res.subsample_factor) == (0.45, 0.25, 0.80, 0.25, 1, 8))
    patch_order = []
    if _REF in transformer:
        _check_state(ref, cache, cache_classes, "RefKVCacheState")
        _require(ref.refresh_steps_str == ("none" if preset == "Max Speed" else "auto"))
        _require((ref.cache_mode, ref.start_step, ref.end_block, ref.min_ref_tokens,
                  ref.ram_limit_gib, ref.ram_limit_bytes) == ("all_refs", 1, 0, 448, 16, 16 << 30))
        _require(type(blocks) is dict and 0 < len(blocks) <= 4096)
        for key, patch in blocks.items():
            _require(type(patch) is cache._RefKVBlockPatch and vars(patch).keys() == {"block_index", "previous"})
            _require(type(patch.block_index) is int and key == ("double_block", patch.block_index)
                     and patch.previous is None)
            patch_order.append(patch.block_index)
        _require(set(patch_order) == set(range(len(patch_order))))
    else:
        _require(not any(type(p).__name__ == "_RefKVBlockPatch" for p in blocks.values()))
    # Core iterates the dictionaries in insertion order. The general v6
    # descriptor already signs settings and the ordered callable lists.
    order = {group: list(wrappers[group]) for group in ("outer_sample", "calc_cond_batch", "diffusion_model")
             if group in wrappers}
    _require(all(all(k is None or type(k) is str for k in keys) for keys in order.values()))
    return {"profile": 1, "source": _MAIN, "cache_source": _CACHE, "preset": preset,
            "wrapper_order": order, "cache_blocks": patch_order}


def accelerator_signature(transformer, wrappers):
    """None leaves the pre-existing v6 signature byte-for-byte unchanged."""
    if not isinstance(wrappers, dict):
        return None
    patches = transformer.get("patches_replace")
    blocks = (patches.get("dit") or {}) if isinstance(patches, dict) else {}
    if not (any(k in transformer for k in _KEYS)
            or any(isinstance(d, dict) and any(k in d for k in _KEYS) for d in wrappers.values())
            or (isinstance(blocks, dict) and any(type(p).__name__ == "_RefKVBlockPatch"
                                                for p in blocks.values()))):
        return None
    try:
        return _audit(transformer, wrappers, blocks)
    except Exception:
        return {"unsupported": ACCELERATOR_REASON}
