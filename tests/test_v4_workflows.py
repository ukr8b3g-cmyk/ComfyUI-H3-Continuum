"""Distribution and connection checks for the V4 examples."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PureWindowsPath
from zipfile import ZipFile

import pytest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
STANDARD = "MiniMax_H3_Continuum_V4"
PIKA = STANDARD + "_Pika"
ACCELERATOR = STANDARD + "_Accelerator"


@pytest.mark.parametrize("name", [STANDARD, PIKA, ACCELERATOR])
def test_gallery_workflow_and_input_package_match(name):
    graph = EXAMPLES / "workflows" / (name + ".json")
    payload = graph.read_bytes()
    assert (EXAMPLES / graph.name).read_bytes() == payload
    assert (EXAMPLES / (name + ".jpg")).read_bytes().startswith(b"\xff\xd8\xff")
    nodes = json.loads(payload)["nodes"]
    images = {node["widgets_values_named"]["image"] for node in nodes if node["type"] == "LoadImage"}
    assert images == (set() if name == STANDARD else {"alpine-skater.webp"})
    assert sum(node["type"] == "LoadImage" for node in nodes) == len(images)
    with ZipFile(graph.with_suffix(".zip")) as archive:
        assert archive.testzip() is None
        assert sorted(archive.namelist()) == sorted([graph.name, *("input/" + fn for fn in images)])
        assert archive.read(graph.name) == payload
        for filename in images:
            assert archive.read("input/" + filename) == (ROOT / "docs/images/v4" / filename).read_bytes()
    for node in nodes:
        assert node["widgets_values"] == list(node["widgets_values_named"].values())
        for key, value in node["widgets_values_named"].items():
            if key.endswith("_name") or key in {"filename_prefix", "image"}:
                path = PureWindowsPath(value)
                assert not path.drive and not path.root and ".." not in path.parts


@pytest.mark.parametrize("name", [STANDARD, PIKA, ACCELERATOR])
def test_v4_links_and_review_defaults(name):
    graph = json.loads((EXAMPLES / (name + ".json")).read_bytes())
    nodes = {node["id"]: node for node in graph["nodes"]}
    values = {key: node["widgets_values_named"] for key, node in nodes.items()}
    assert len(nodes) == len(graph["nodes"])
    destinations = {}
    seen = set()
    for link, src, slot, dst, port, kind in graph["links"]:
        output = nodes[src]["outputs"][slot]
        socket = nodes[dst]["inputs"][port]
        assert link not in seen and socket["link"] == link and link in output["links"]
        assert output["type"] == kind and socket["type"] in (kind, "*")
        seen.add(link)
        destinations[dst, socket["name"]] = src
    assert seen == {i["link"] for n in nodes.values() for i in n["inputs"] if i["link"] is not None}
    assert seen == {v for n in nodes.values() for o in n["outputs"] for v in (o["links"] or [])}
    assert nodes[312]["type"] == "H3ContinuumSamplerV39"
    assert nodes[312]["properties"]["ver"].split(".")[0] == "4"
    s = values[312]
    assert not s["run_name"] and not s["project_id"] and not s["take_revision_id"]
    assert s["take_group"] == 0 and s["take_action"] == "Automatic"
    assert s["run_storage"] == "Save + Auto Resume" and s["prompt_mode"] == "Timeline"
    assert destinations[312, "sequence_prompt"] == 188
    prompt = values[188]["value"].splitlines()
    assert prompt.index("[Chunk 1]") == 0
    if name == PIKA:
        assert s["generation_mode"] == "Full Run" and (s["chunks"], s["chunk_seconds"]) == (1, 5)
        assert (s["width"], s["height"], values[228]["fps"]) == (1536, 864, 24)
        assert s["base_seed"] == 231781 and s["control_after_generate"] == "fixed"
        assert hashlib.sha256(values[188]["value"].encode()).hexdigest() == (
            "2a7e2dfaf7540d07bede51ce7aff7928d1a0dd0534d4363695306c0090f906cf"
        )
    else:
        assert s["generation_mode"] == "Review Each Chunk" and (s["chunks"], s["chunk_seconds"]) == (2, 5)
        assert (s["width"], s["height"], values[228]["fps"]) == ((512, 288, 24) if name == STANDARD else (704, 416, 24))
        assert prompt.index("[Chunk 2]") > 1
        assert destinations[312, "model"] == destinations[153, "model"]
    assert destinations[228, "images"] == destinations[228, "audio"] == 306
    assert destinations[191, "video"] == 228
    assert destinations[312, "video_vae"] == destinations[344, "video_vae"] == 135
    assert destinations[312, "audio_vae"] == destinations[344, "audio_vae"] == 136
    types = {node["type"] for node in nodes.values()}
    if name == STANDARD:
        assert {node["properties"]["cnr_id"] for node in nodes.values()} == {"comfy-core", "comfyui-h3-continuum"}
        assert "LoraLoaderModelOnly" not in types
        assert values[147]["unet_name"].endswith("minimax_h3_fl2va_pruned_int8_convrot.safetensors")
        assert values[153]["steps"] == 20 and destinations[312, "model"] == 147
        assert (312, "first_frame") not in destinations and (312, "reference_images") not in destinations
    elif name == PIKA:
        assert {node["properties"]["cnr_id"] for node in nodes.values()} == {"comfy-core", "comfyui-h3-continuum"}
        assert values[147]["unet_name"].endswith("Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors")
        assert values[100]["lora_name"].endswith("pika_h3_flex_ref2va_v1_bf16.safetensors")
        assert values[100]["strength_model"] == 1 and values[240]["attention"] == "comfy kitchen attention"
        assert [destinations[n, "model"] for n in (100, 240, 312)] == [147, 100, 240]
        assert destinations[312, "sigmas"] == 153 and nodes[153]["type"] == "ManualSigmas"
        assert destinations[312, "sampler"] == 139 and values[139]["sampler_name"] == "lcm"
        assert values[153]["sigmas"] == "1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0"
        assert destinations[312, "reference_images"] == 348 and (312, "first_frame") not in destinations
        assert values[348]["reference_use"] == "All chunks" and destinations[348, "reference_image_1"] == 301
    else:
        assert values[147]["unet_name"].endswith("Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors")
        assert values[100]["lora_name"].endswith("minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors")
        assert values[100]["strength_model"] == 1 and values[153]["steps"] == 8
        assert [destinations[n, "model"] for n in (100, 361, 240, 9911, 312)] == [147, 100, 361, 240, 9911]
        assert nodes[9911]["type"] == "MiniMaxH3Accelerator" and values[9911]["preset"] == "Balanced"
        assert values[240]["attention"] == "comfy kitchen attention"
        assert values[361]["tiny_vae"] == "none" and (361, "vae") not in destinations and (361, "audio_vae") not in destinations
        assert destinations[312, "reference_images"] == 348 and (312, "first_frame") not in destinations
        assert values[348]["reference_use"] == "All chunks"
        assert destinations[348, "reference_image_1"] == 301 and (348, "reference_image_2") not in destinations


def test_light_bundle_has_one_shared_reference():
    with ZipFile(EXAMPLES / (STANDARD + "_Light.zip")) as archive:
        assert archive.testzip() is None
        members = archive.namelist()
        assert sorted(members) == sorted([
            STANDARD + ".json", PIKA + ".json", ACCELERATOR + ".json",
            "input/alpine-skater.webp", "START_HERE_EN.txt", "START_HERE_JA.txt",
        ])
        for name in (STANDARD, PIKA, ACCELERATOR):
            assert archive.read(name + ".json") == (EXAMPLES / (name + ".json")).read_bytes()
        assert archive.read("input/alpine-skater.webp") == (ROOT / "docs/images/v4/alpine-skater.webp").read_bytes()
