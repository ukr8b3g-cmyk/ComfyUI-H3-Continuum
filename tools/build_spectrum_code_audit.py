"""Developer-only generator for fixed, source-verified Spectrum audit profiles."""
import argparse
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import sys
import types


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-root", type=Path)
    parser.add_argument("--public-root", type=Path)
    parser.add_argument("--public-030-root", type=Path, help="Build the independent 0.2.30 stable profile")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("spectrum_audit_builder", root / "spectrum_signature.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    result = {"format_version": 1, "python_minor": list(sys.version_info[:2]), "profiles": {}}
    if args.public_030_root:
        providers = [("public030", args.public_030_root)]
    elif args.local_root and args.public_root:
        providers = [("local", args.local_root), ("public", args.public_root)]
    else:
        parser.error("provide both legacy roots or --public-030-root")
    if args.reverse:
        providers.reverse()
    for name, provider_root in providers:
        folder = provider_root / "comfyui_spectrum_h3"
        source, metadata_file = adapter._select_source_profile(folder)
        for filename, digest in source.items():
            if adapter._source_digest(folder / filename) != digest:
                raise ValueError("unaudited provider source: " + filename)
        metadata_path = root / adapter._runtime_metadata_file(metadata_file)
        if args.public_030_root:
            if source is not adapter.PUBLIC_SOURCE_030:
                raise ValueError("expected Spectrum 0.2.30")
        else:
            metadata_bytes = metadata_path.read_bytes()
            metadata = json.loads(metadata_bytes)
        namespace = types.ModuleType("spectrum_code_audit_" + name)
        namespace.__path__ = [str(provider_root)]
        sys.modules[namespace.__name__] = namespace
        prefix = namespace.__name__ + ".comfyui_spectrum_h3"
        filenames = sorted(source, reverse=args.reverse)
        modules = {}
        for filename in filenames:
            module = importlib.import_module(prefix if filename == "__init__.py" else prefix + "." + Path(filename).stem)
            if Path(module.__file__).resolve() != (folder / filename).resolve():
                raise ValueError("unexpected provider module path")
            if not args.public_030_root and not adapter._same_except_code_digest(adapter._module_callables(module), metadata["modules"][filename]):
                raise ValueError("legacy provider structure differs: " + filename)
            modules[filename] = adapter._module_callables(module, code_digest=adapter._stable_code_digest)
        if args.public_030_root:
            result = {"format": "audited_spectrum_stable_v1", "python_minor": list(sys.version_info[:2]),
                      "source_sha256": source, "modules": modules}
        else:
            result["profiles"][hashlib.sha256(metadata_bytes).hexdigest()] = {"source_sha256": source, "modules": modules}
    args.output.write_text(json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n", encoding="ascii")
    print(json.dumps({"output": str(args.output), "python_minor": result["python_minor"],
                      "modules": [len(modules)] if args.public_030_root else [len(p["modules"]) for p in result["profiles"].values()]}))


if __name__ == "__main__":
    main()
