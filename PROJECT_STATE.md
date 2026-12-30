# H3 Continuum 4.0.1 — V4 source status

The examples on main use text only for Standard and one shared WebP for Pika and Accelerator. The v4.0.0 tag preserves the original samples.

Package **4.0.1** repairs Run Storage path handling in the V4 workflow family. The [3.10.4 release](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/releases/tag/v3.10.4) remains the reference for the preceding generation. Registry submission remains on hold.

## Current scope

- The 4.0.1 repair shortens new raw and temporary filenames and checks the selected destination before sampling. Existing Runs, Takes and recorded filenames remain valid; the exact environment of the new error reporter remains unverified.

- The Standard, Pika and Accelerator examples use the registered V3.9 Sampler. The public set stays at twelve nodes. Saved widget order, Run Storage v3, State, Session, Sampling v6 and Graph v4 retain their existing contracts.
- Previously distributed V3.8X2 and V3.9 graphs remain available. Existing Takes are never upgraded to reusable solely because an audit profile was added.
- The package improves the handling of temporary read failures, interrupted lock writes, external seed controls and oversized cache entries. Optional provider checks cover specific Kitchen, Spectrum, KJ and Accelerator builds.
- The V4 workflow examples do not make Accelerator or KJNodes mandatory for the base package. The release notes separate the tested GPU configuration from CPU-only checks.

[English](README.md) · [日本語](README_JA.md) · [Release notes](docs/RELEASE_NOTES_V401.md) · [Changelog](CHANGELOG.md) · [Earlier versions](docs/PREVIOUS_VERSIONS.md) · [Previous source record](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/907e7282ce1d6f6efc7d3bdf7d19414238f43a0d/PROJECT_STATE.md)
