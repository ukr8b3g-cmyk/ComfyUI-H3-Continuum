from __future__ import annotations

import configparser
from pathlib import Path
import re
import tomllib

import pytest


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_VERSION = "4.0.1"
PREVIOUS_RELEASE = "4.0.0"


def test_release_metadata_is_consistent():
    version_source = (ROOT / "version.py").read_text(encoding="utf-8")
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    metadata = configparser.ConfigParser()
    metadata.read(ROOT / "metadata.ini", encoding="utf-8")

    assert f'PACKAGE_VERSION = "{EXPECTED_VERSION}"' in version_source
    assert pyproject["project"]["version"] == EXPECTED_VERSION
    assert metadata["project"]["version"] == EXPECTED_VERSION


def test_current_readmes_identify_the_workflow_family():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_ja = (ROOT / "README_JA.md").read_text(encoding="utf-8")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

    assert readme.startswith(f"# ComfyUI-H3-Continuum {EXPECTED_VERSION} — V4\n")
    assert readme_ja.startswith(f"# ComfyUI-H3-Continuum {EXPECTED_VERSION} — V4\n")
    assert f"## {EXPECTED_VERSION}" in changelog


@pytest.mark.parametrize("name", [
    "INSTALL_JA.txt", "PACKAGE_INFO_JA.txt", "PACKAGE_VALIDATION.txt", "PROJECT_STATE.md",
])
def test_version_and_setup_links_do_not_advertise_a_different_package(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    assert f"H3 Continuum {EXPECTED_VERSION}" in text.splitlines()[0]
    assert "V4" in text.splitlines()[0]
    assert f"docs/RELEASE_NOTES_V{EXPECTED_VERSION.replace('.', '')}.md" in text
    assert "docs/PREVIOUS_VERSIONS.md" in text
    for version in re.findall(r"(?:releases/download/v|comfy node install comfyui-h3-continuum@)([0-9.]+)", text):
        assert version == EXPECTED_VERSION
    if name == "INSTALL_JA.txt":
        for graph in ("MiniMax_H3_Continuum_V4.zip", "MiniMax_H3_Continuum_V4_Pika.zip",
                      "MiniMax_H3_Continuum_V4_Accelerator.zip"):
            assert graph in text
            assert (ROOT / "examples" / "workflows" / graph).is_file()


def test_previous_release_downloads_are_versioned_together():
    text = (ROOT / "docs/PREVIOUS_VERSIONS.md").read_text(encoding="utf-8")
    assert f"releases/tag/v{PREVIOUS_RELEASE})" in text
    assert f"/releases/download/v{PREVIOUS_RELEASE}/ComfyUI-H3-Continuum-v{PREVIOUS_RELEASE}.zip" in text
    assert f"/releases/download/v{PREVIOUS_RELEASE}/SHA256SUMS.txt" in text


@pytest.mark.parametrize("name", ["README.md", "README_JA.md"])
def test_current_readme_notes_link_matches_its_version(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    target = f"docs/RELEASE_NOTES_V{EXPECTED_VERSION.replace('.', '')}.md"
    assert set(re.findall(r"\]\((docs/RELEASE_NOTES_[^)]+)\)", text)) == {target}
    notes = (ROOT / target).read_text(encoding="utf-8")
    assert EXPECTED_VERSION in notes.splitlines()[0]


@pytest.mark.parametrize("name", ["README.md", "README_JA.md"])
def test_current_examples_match_the_package_major_and_ship_in_both_archives(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    family = "MiniMax_H3_Continuum_V" + EXPECTED_VERSION.split(".")[0]
    expected = {
        f"examples/workflows/{family}{variant}.{extension}"
        for variant in ("", "_Pika", "_Accelerator") for extension in ("json", "zip")
    }
    links = set(re.findall(r"\]\((examples/workflows/[^)]+\.(?:zip|json))\)", text))
    assert links == expected
    media = set(re.findall(r"\]\((docs/media/[^)]+)\)", text))
    previews = {Path(link).stem for link in media if link.endswith(".webp")}
    clips = {Path(link).stem for link in media if link.endswith(".mp4")}
    assert previews and previews == clips
    for filename in links | media:
        assert (ROOT / filename).is_file()
    for manifest in ("MANIFEST.sha256", "REGISTRY_MANIFEST.sha256"):
        entries = (ROOT / manifest).read_text(encoding="utf-8").splitlines()
        assert (links | media) <= {line[66:] for line in entries}
