# Set up a V4 workflow

[Quick start](../README.md) · [日本語](V4_WORKFLOWS_JA.md) · [Earlier workflows](PREVIOUS_VERSIONS.md)

Start with Standard for text only. Pika and Accelerator share one skater photo.

## 1. Install once

1. Start with a ComfyUI build that supports MiniMax H3 and the selected weight formats. The test machine used Core 0.50.0. Check that the **Load CLIP** type list contains `minimax`.
2. Place a single Continuum package under `ComfyUI/custom_nodes/ComfyUI-H3-Continuum/`. Check that `__init__.py`, `version.py` and `web/` are directly inside it. Keep backups outside `custom_nodes`. Continuum needs no extra pip packages for Standard or Pika.
3. For Accelerator only, install [KJNodes](https://github.com/kijai/ComfyUI-KJNodes) and [MiniMax H3 Accelerator](https://github.com/skolastick/ComfyUI-MiniMaxH3-Accelerator). Check that your Core and GPU offer `comfy kitchen attention` in **Model Attention Backend**. The tested combination used KJNodes 1.5.6, [Accelerator 1.1.0](https://github.com/skolastick/ComfyUI-MiniMaxH3-Accelerator/commit/9ced63c0434fd7acb5f5c2f359185148824c9907) and comfy-kitchen 0.2.45. Spectrum and SageAttention are optional and absent from both examples.
4. Install the weights in the next table. Fully restart ComfyUI, then hard-refresh its tab with **Ctrl+F5**. Check the startup log for `H3 Continuum 4.0.1 loaded`.

## 2. Pick the weights

Use the **three shared files** and the row or rows for your workflow. The links open the file pages at the model publishers. The example ZIPs contain no model weights. **Keep the CLIP, video VAE and audio VAE for Pika.** The Pika graph does not load the Standard FL2VA diffusion model.

|  | File · ファイル | ComfyUI folder |
| --- | --- | --- |
| Standard · FL2VA | [minimax_h3_fl2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | `models/diffusion_models/minimax/` |
| Pika / Accelerator · Ref2VA | [Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors](https://huggingface.co/OliviaRossi/Minimax-H3-SingularityV3-x-10ErosMax-Ref2VA/blob/b1ffe8934a645a78b09271f6082681fd0544c2c7/Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors) | `models/diffusion_models/minimax/` |
| Pika · LoRA | [pika_h3_flex_ref2va_v1_bf16.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/pika_h3_flex_ref2va_v1_bf16.safetensors) | `models/loras/minimax/` |
| Accelerator · LoRA | [minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors](https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors) | `models/loras/minimax/` |
| Shared · CLIP | [qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | `models/text_encoders/` |
| Shared · Video VAE | [minimax_h3_video_vae_int8_convrot.safetensors](https://huggingface.co/Kijai/MiniMax-H3-experimental/blob/43680538b2fc75274b1852b41b1e9cc7956b5dfb/minimax_h3_video_vae_int8_convrot.safetensors) | `models/vae/` |
| Shared · Audio VAE | [minimax_h3_audio_vae_fp32.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/vae/minimax_h3_audio_vae_fp32.safetensors) | `models/vae/` |

**Check the video VAE source.** All three examples were tested with the Kijai file (3,171,670,912 bytes, SHA-256 starts with `9bb2d96f218c`). Comfy-Org also hosts a different file under the same name. Keep your existing VAE in place. Use a separate subfolder and select the intended file in the loader if you have both.

Set **Load CLIP → type** to `minimax`. If you use shared model folders, select the actual files in the loaders. There is no need to duplicate them just to match the example paths. Quantized weights require compatible hardware and Core support.

## 3. Open the example

Standard needs only the JSON. For Pika and Accelerator, copy the same `input/alpine-skater.webp` to `ComfyUI/input/` once. Drop the JSON onto a new canvas.

### Pika · Render the skating shot in one run

[Singularity + Pika ZIP](../examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip) · [JSON](../examples/workflows/MiniMax_H3_Continuum_V4_Pika.json) · [Reference](images/v4/alpine-skater.webp) · [Result](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/ice.mp4)

1. In **01**, choose Singularity Raw Ref2VA and Pika H3 Flex **Ref2VA** at strength 1.0. Leave out baked Turbo weights, FL2VA LoRAs and LightX2V. You can run this graph without KJNodes or Accelerator.
2. **02** sends the skater to `reference_image_1` in **03**. This guides her appearance and leaves the opening composition free to change.
3. **04** uses `Full Run`, one five-second chunk at 1536 × 864, 24 fps and fixed seed `231781`. Press **Run** once. Check the video in **06**. There is no second queue.

**Six LCM steps** use these seven Manual Sigmas values including the final zero. MODEL passes through the LoRA and Kitchen to the Sampler. Manual Sigmas has no MODEL input.

~~~text
1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0
~~~

### Standard · Text only

[Standard ZIP](../examples/workflows/MiniMax_H3_Continuum_V4.zip) · [JSON](../examples/workflows/MiniMax_H3_Continuum_V4.json)

Enter both chunks in **Text (Multiline)** before the first run. Leave **First Image** disconnected.
- **04** decodes and finalizes the accepted video and audio. **05** saves the MP4 and shows status reports. Keep the two VAE connections separate.
- FL2VA · 512 × 288 · Euler · simple · 20 steps · no LoRA

### Accelerator · One reference

[Accelerator ZIP](../examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.zip) · [JSON](../examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.json) · [R1](images/v4/alpine-skater.webp)


704 × 416, two 5-second chunks.
**01** loads the regular **Raw Ref2VA** model. Apply the separate LightX2V Ref2V v1.1 LoRA **once**, at strength 1.0. This example uses eight steps with that pairing. A TurboFusion model with a baked-in speed LoRA would be a different configuration.

- Keep **Model Preview Override** on the MODEL path. Set `tiny_vae` to `none` and leave its `vae` and `audio_vae` inputs empty. The Sampler and Decode Cache Helper still need their VAEs.
- Select `comfy kitchen attention` and `Balanced`. Connect the skater to R1 only and select **All chunks**. The final MODEL feeds both BasicScheduler and the Sampler. RefKVCache may be skipped with one reference.
- **04** is the Sampler. **05** and **06** decode, assemble and save. Decode Cache Helper is Off for this comparison. RefKVCache is an independent optimization inside Accelerator. It can skip a small reference set.
- To check a provider problem, bypass Accelerator in a copy **before** starting a separate Run. Keep the same MODEL path into both consumers. Changing the provider or preset midway can invalidate a saved prefix.

## 4. Finish the ten seconds (Standard and Accelerator)

Use `Run → Review Each Chunk`, fixed seed and `Progress → On — Resume and Takes available`. Enter both chunks before pressing **Run**. Leave Run Name blank for an automatic ID or pick a new unique name. Save your own copy of the graph after it opens so you can return to that ID.

### Keep the latest Take

Watch the first five seconds. On the Sampler, choose **Use it and continue**. Look for a check mark, then press **Run** in ComfyUI. Leave both prompt sections and the seed as they were.

![The check mark identifies the action that will run next](images/v4/continue-selected.png)

### Pick a Take from history

Open **Render History**. If you have several Takes, find the one you want with **Previous Take** or **Next Take**. Click **Continue From Here**. Check the **Next Queue** line before pressing **Run**. Just browsing the history leaves the queued selection unchanged.

![The Next Queue line confirms that the first Take will be reused](images/v4/history-continue.png)

### Check the result

For Standard and Accelerator, **Saved sequence is complete** appears after the second run. You should find both the five-second review and the finished ten-second MP4 under `ComfyUI/output/video/`. The second run reuses the first chunk and samples only the next one.

![The Sampler shows a completed sequence and two Takes](images/v4/sequence-complete.png)

For a new project, reopen a fresh example or give it a different Run Name. Do not share a Run Name across unrelated jobs. Keep `output/h3_continuum/runs/` intact. Changing temporary storage does not move this folder.

[Prompt examples](PROMPT_EXAMPLES.md) · [Savepoints](TAKE_WALKTHROUGH.md) · [Second Pass](SECOND_PASS_GUIDE.md) · [What was tested](RELEASE_NOTES_V401.md)
