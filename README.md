# ComfyUI-H3-Continuum 4.0.1 — V4

[日本語](README_JA.md) · [Download 4.0.1](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/releases/download/v4.0.1/ComfyUI-H3-Continuum-v4.0.1.zip) · [Setup and models](docs/V4_WORKFLOWS.md) · [Release notes](docs/RELEASE_NOTES_V401.md) · [Earlier workflows](docs/PREVIOUS_VERSIONS.md)

**Keep your first five seconds. Try another take of what comes next.** Continuum lets you build a MiniMax H3 video in sections called *chunks*. Review a section, keep a *Take* you like, then continue the motion and audio from that point.

**New in 4.0.1** — Shorter Run Storage filenames, real preflight checks and readable path errors. Existing Runs and Takes are preserved.

**New in 4.0.0** — Continuum protects saved Takes when a history read fails, improves continuation with external seeds, Kitchen, Spectrum and KJ, and supports the optional MiniMax H3 Accelerator.
## Across the ice in five seconds

**For sound**, press ▶ in the player below, then click the speaker icon to unmute.

https://github.com/user-attachments/assets/3301a0ed-450c-4c5a-8b79-c2b6b6faf8a0

[Get this workflow and image](examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip) · [Prompts and render settings](docs/V4_SAMPLES.md)

The camera tracks the skater from her first push to a glide on one blade. We used one portrait reference and rendered the full five seconds with **Singularity V3 × 10ErosMax Raw and Pika H3 Flex Ref2VA**.

## Choose a V4 workflow

**[Download all three lightweight workflows](examples/MiniMax_H3_Continuum_V4_Light.zip)** (359 KiB). Standard needs no image. Pika and Accelerator share one WebP.

| Goal | Workflow and image | Starting settings |
| --- | --- | --- |
| Start from text | **[Standard ZIP](examples/workflows/MiniMax_H3_Continuum_V4.zip)** · [JSON](examples/workflows/MiniMax_H3_Continuum_V4.json) | No image. Official FL2VA, no LoRA, 512 × 288, 20 steps. Review after each 5 s. |
| Try the skating shot above | **[Singularity + Pika ZIP](examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip)** · [JSON](examples/workflows/MiniMax_H3_Continuum_V4_Pika.json) | One appearance reference. LCM, 6 steps, 1536 × 864. Press Run once. |
| Continue with one reference | **[Accelerator ZIP](examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.zip)** · [JSON](examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.json) | Singularity + LightX2V, 704 × 416, 8 steps, 2 × 5 s. Requires KJNodes and Accelerator. |

1. [Install Continuum and choose the weights](docs/V4_WORKFLOWS.md). Each ZIP includes the graph and pictures. Get the weights separately.
2. Standard needs only the JSON. For Pika and Accelerator, copy the same `input/alpine-skater.webp` to `ComfyUI/input/` once. Drop the JSON onto a new canvas.
3. Check the loaders and press **Run**. Pika finishes in one run. For Standard and Accelerator, watch the first five seconds, select **Use it and continue** on the Sampler and press **Run** again.

**Upgrading?** Keep your existing workflows, Takes and external nodes. V4 names the examples for package 4.x. The Sampler and Reference Images still say **V3.9** for compatibility. Restart ComfyUI and refresh your browser with **Ctrl+F5**.

## Give me a smile! · 5 seconds

https://github.com/user-attachments/assets/3129c203-fc4d-4557-bda5-4120ae45836d

[Reference and prompt](docs/V4_SAMPLES.md#dasiwa)

The photographer turns, says “Give me a smile!”, takes the picture and lowers her camera with a grin. We reused just her portrait from the harbor scene and moved the action to a flower arch. This fresh five-second render uses **DaSiWa GXS3 v6** with **Pika H3 Flex Ref2VA** and the same six-step schedule as the skating shot.

## Dialogue and close-up motion

### At the harbor · 2 × 5 s

https://github.com/user-attachments/assets/da86dd62-76e6-4052-b8c1-538953b549c2

### Blue morpho · 5 s

https://github.com/user-attachments/assets/888d67d5-e701-424c-866f-8a215d213ef5

The harbor uses official Ref2VA. The butterfly and the rainy street below use official FL2VA. All three use no LoRA.

## Make ten seconds in two runs

1. **Tell the whole story first.** In the Standard graph, find **Text (Multiline)** in group **02**. It feeds the Sampler's **Sequence Prompt**. Use `Timeline`. Put each header on a line of its own.
2. **Generate the first half.** In **03** check `Chunks` = 2, `Seconds per Chunk` = 5 and `Total Length` = 10 seconds. Set `Run` to `Review Each Chunk`, `Progress` to `On — Resume and Takes available` and `Control After Generate` to `fixed`. At `Ready to Queue`, press ComfyUI **Run** (`Queue`).
3. **Keep the take.** Watch the first five seconds. Choose `Use it and continue` on the Sampler, then press **Run** again. Leave the entire script and settings unchanged. The second run should reuse Chunk 1, sample only Chunk 2 and save the ten-second MP4 in `ComfyUI/output/video/`.

![The check mark beside Use it and continue means the next action is selected. Press Run to start it.](docs/images/v4/continue-selected.png)

The check mark means the action is selected. **Run** starts it. When you see `Saved sequence is complete`, both chunks are saved.

For example, *“She glides across the lake, then lifts one leg”* becomes two instructions. Chunk 2 starts with the first action already in progress.

```text
[Chunk 1]
The skater pushes off twice and settles into a long glide to the right.
Her arms are outstretched. The camera tracks beside her.

[Chunk 2]
Still gliding to the right, she lifts her free leg behind her.
She holds the pose as the same camera follows.
```

Use `Timeline` for numbered chunks or time ranges. Choose `List` for blocks separated by a line containing `---`. `Fixed` repeats one prompt. [Three copyable templates and a dialogue example](docs/PROMPT_EXAMPLES.md) · [H3 prompt skill](write-h3-v39-reference-prompts.zip)

## Make 15 seconds in one run

**After the rain · 15 s** · [Opening image and three-part prompt](docs/V4_SAMPLES.md)

https://github.com/user-attachments/assets/c290381b-4694-459c-a697-c9cfbfc99d3b

<details>
<summary>Alternative previews and original MP4 files</summary>

Original MP4 files · [Ice](docs/media/v4/ice.mp4) · [Photographer](docs/media/v4/dasiwa.mp4) · [Harbor](docs/media/v4/harbor.mp4) · [Butterfly](docs/media/v4/wing.mp4) · [Rain](docs/media/v4/lantern.mp4)

![A skater pushes off and opens her arms as she balances on one blade](docs/media/v4/ice.webp)

![A photographer turns under a flower arch and lifts her camera](docs/media/v4/dasiwa.webp)

![A photographer asks a question and a traveler answers](docs/media/v4/harbor.webp)

![A blue butterfly opens its wings on a fingertip](docs/media/v4/wing.webp)

![A woman holds a red paper umbrella on a rain-washed stone lane](docs/media/v4/lantern.webp)

</details>

She turns to the camera, says “ねえ、雨やんだみたい” (“Hey, I think the rain has stopped”), then turns away and walks down the lane. The two joins are at about 5.17 and 10.13 seconds.

To try this, open a fresh copy of Standard and choose a new Run Name. Set `Chunks` to 3, `Seconds per Chunk` to 5 and `Run` to `Full Run`. Write all three sections before you press **Run** once in ComfyUI. We made a single 1280 × 736 render at 24 steps with no LoRA.

## Choose what happens next

| On the Sampler | Result |
| --- | --- |
| `Try this chunk again` | Generate another Take of the current section. Keep earlier accepted sections. |
| `Use it and finish the rest` | Keep this Take and generate all remaining sections. |
| `Render History` → `Continue From Here` | Choose a saved Take and branch from it. Press **Run** to generate the next section. |
| `Use This Take` | Select an existing result. Decoding and saving can still run. |
| `Back to Settings` / `Return to Review` | Inspect the settings or return to Review without queuing work. |

To name a favorite Take, turn on the optional [Project / Take Manager](docs/TAKE_WALKTHROUGH.md). It adds a panel and no graph node. You can keep using Review without it.

## If something looks wrong

- **The action repeats.** Make sure both headers were in the same prompt at the first Queue. Describe the next action, keeping the previous end pose. Check that `Regenerate From` is `Auto`.
- **The Take is read-only.** Open Render History and check the reason. Keep the original Take. Compare a new Run with the Standard graph or [check the preview wiring](docs/V4_WORKFLOWS.md). A new version cannot make previously unverified Takes reusable automatically.
- **Saving fails.** Check free space and access to `output/h3_continuum/runs/`. Temporary storage is separate. Stop and check that the original drive is available before starting again. If Windows reports `os error 3`, try a short Run Name in a fresh Run or a shorter output path; preserve existing Takes. The updated source tests the actual raw destination before sampling and reports the attempted path.
- **Later chunks get darker.** Inspect transitions before continuing. A change in brightness, a missed line or loss of detail can still occur. Test a new Take of the affected section before building on it.

[Detailed setup](docs/V4_WORKFLOWS.md) · [Reference images](docs/V39_REFERENCE_INLINE.md) · [Second Pass](docs/SECOND_PASS_GUIDE.md) · [Issues](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/issues)

[MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md). Check the terms of the weights and extensions you choose.
