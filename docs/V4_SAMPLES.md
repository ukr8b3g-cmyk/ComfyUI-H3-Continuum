# H3 Continuum V4 · Five studies in motion / 動きの作例

[English](../README.md) · [日本語](../README_JA.md) · [Local video player / ローカル再生](media/v4/index.html)

[Weights and setup](V4_WORKFLOWS.md) · [モデルと導入手順](V4_WORKFLOWS_JA.md)

All five clips use Timeline, 24 fps, five seconds per chunk and Kitchen INT8. None use Accelerator, KJ Preview Override or Spectrum. Use a new Run after changing the model or references. Results can vary across machines.

全作例ともTimeline、24fps、1チャンク5秒、Kitchen INT8です。Accelerator、KJ Preview Override、Spectrumは使っていません。モデルや参照の変更後は新規Runで始めてください。環境によって結果は変わります。

Use the [original v4.0.0 workflows](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/tree/v4.0.0/examples/workflows) for these renders. The lightweight examples use a different input setup.

以下の作例を再現する場合は、上記リンクの公開時のワークフローを使ってください。軽量版は画像の配線と形式が異なります。

## Across the ice / 氷上の滑走

[Singularity + Pika ZIP](https://raw.githubusercontent.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/v4.0.0/examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip) · Raw Ref2VA → Pika H3 Flex Ref2VA (1.0) → Kitchen → Sampler · LCM · 6 steps

Open the included graph and use the skater as R1. Run once. The following schedule is already in Manual Sigmas. The official H3 instructions below apply only to the harbor, butterfly and rainy street.

同梱の画像をR1に指定し、そのまま1回実行します。次の値はManual Sigmasに設定済みです。下の公式H3用の配線変更は不要です。

`1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0`

The README uses silent animated previews. Select a clip to open its MP4. In the extracted package, open `docs/media/v4/index.html` to hear the original audio alongside the video. Playback on the file page depends on the host and browser.

READMEのプレビューは無音です。映像を選ぶとMP4が開きます。パッケージ展開後は `docs/media/v4/index.html` をブラウザーで開くと、5本を音声付きで再生できます。MP4リンク先の再生方法は表示環境によって異なります。

## Official H3 settings for the other three clips / 公式H3で作った残り3本の設定

Euler · simple · 24 steps · denoise 1.0 · no LoRA / LoRAなし

1. Open a copy of the starting graph listed below. Give it a fresh Run Name. Save the linked input images under `ComfyUI/input/` and select them in **Load Image**.
2. Place **Model Attention Backend** directly after **Load Diffusion Model**. Choose `comfy kitchen attention`. Connect its MODEL output to **both** the scheduler and the Sampler. Set **BasicScheduler** to 24 steps and **Decode Cache Helper** to `Off`.
3. Set **Size Source** to `Manual`. Enter the width, height and seed listed under the clip. Keep **Control After Generate** on `fixed`.
4. Expand the prompt under the clip. Paste the **entire** block into **Text (Multiline)** in group **02**. It feeds **Sequence Prompt** on the Sampler. Set the chunk count and Run mode before the first Queue.

1. 下表のグラフを別名で保存し、未使用のRun Nameで始めます。各作例の画像リンクからファイルを `ComfyUI/input/` に保存し、**Load Image** で選びます。
2. **Load Diffusion Model** の直後に **Model Attention Backend** を置き、`comfy kitchen attention` を選びます。MODEL出力をスケジューラーとSamplerの**両方**につなぎ、**BasicScheduler** を24ステップ、**Decode Cache Helper** を `Off` にします。
3. **Size Source** を `Manual` に変更し、各動画の下にある幅・高さ・シードを入力します。**Control After Generate** は `fixed` のままにします。
4. 各動画の「入力したプロンプトを表示」を開き、グループ **02** の **Text (Multiline)** に**全文**を貼ります。ここがSamplerの **Sequence Prompt** につながっています。最初の実行前にチャンク数とRunモードを設定してください。

| Scene / 作例 | Starting graph / 元のグラフ | Changes / 変更点 |
| --- | --- | --- |
| At the harbor / 港での会話 | V4 Accelerator | Use the official Ref2VA model below. Remove the LoRA, Preview Override and Accelerator from the MODEL path. Keep both references on `All chunks`. Use Review Each Chunk. |
| Blue wings / 青い蝶 | V4 Standard | Keep the official FL2VA model. Connect one image to First Image. Select `Full Run`, 1 chunk and Decode Cache Helper `Off`. |
| After the rain / 雨上がり | V4 Standard | Use the FL2VA model and the single umbrella image below. Select `Full Run`, 3 chunks and Decode Cache Helper `Off`. |

- **港での会話** はAccelerator版の2枚の参照配線を使います。モデルを下記の公式Ref2VAに変更し、LoRA、Preview Override、AcceleratorをMODEL経路から外します。参照は2枚とも `All chunks`。前半を確認してから後半を生成します。
- **青い蝶** は標準版の公式FL2VAを使い、最初の画像1枚を **First Image** に接続します。チャンク数は1、`Full Run`、Decode Cache Helperは `Off` にします。
- **雨上がり** は同じ標準版で最初の画像を和傘の写真に替え、3チャンク、`Full Run`、Decode Cache Helperは `Off` にします。

The videos include the original H3 audio. Sounds and movements can differ from the written directions. The inline previews preserve all 24 frames per second at a smaller display size.

音声もH3の生成結果です。環境音や人物の動作が文章どおりにならない場合があります。ページ内では24fpsを保って表示サイズを縮めています。

## 01 · At the harbor / 港での会話

[![At the harbor / 港での会話](media/v4/harbor.webp)](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/harbor.mp4)

[MP4 · 10 s · 1280 × 736](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/harbor.mp4) · 2 × 5 s · Seed `81623142` · Review Each Chunk

[minimax_h3_ref2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors)

[@R1 · harbor-photographer.png](images/v4/harbor-photographer.png) · [@R2 · harbor-traveler.png](images/v4/harbor-traveler.png)

<details>
<summary>Copy the full Timeline prompt / 入力したプロンプトを表示</summary>

~~~text
[Chunk 1]
subject_definitions:
<Subject 1> is the adult photographer in @R1, with a short black bob, red jacket and silver camera on the left.
<Subject 2> is the man with dark curly hair and a blue shirt in @R2, on the right.
summary:
[reference generation] One warm, naturalistic two-shot in a sunlit seaside village. Two friends stand by the harbor with white houses and a sailboat behind them. An intimate moment, clean, richly detailed travel cinematography, a gentle sea breeze.
retention_analysis:
<Subject 1> and <Subject 2>: partially_preserved. Preserve each face, hairstyle and clothing. Keep the single camera in the woman's hands. Adapt poses for one shared setting.
detailed_description:
[Shot 1] Static eye-level medium two-shot, both faces visible. The photographer looks down at the silver camera in her hands, then turns her eyes to her friend. Her short hair lifts in the breeze. With a playful smile she asks in a warm clear female voice: <d>[English] Guess what I just caught on camera?</d> The man leans in a little, interested and silent. They end looking at each other, the camera still held at her chest.
overall_soundscape:
One close, clear female voice over gentle lapping waves and a faint seabird in the distance.
non_diegetic_music:
N/A
[Chunk 2]
subject_definitions:
<Subject 1> is the adult photographer in @R1 on the left, wearing a red jacket.
<Subject 2> is the curly-haired man in the blue shirt in @R2 on the right.
summary:
[reference generation] Same harbor, same natural light, same steady two-shot. A candid exchange between two friends.
retention_analysis:
<Subject 1> and <Subject 2>: partially_preserved. Keep their faces, hair, clothing, positions and the single silver camera. Let expressions change naturally.
detailed_description:
Continuation of Chunk 1. The photographer is looking at the man, her camera held at her chest. He glances at the lens, raises one eyebrow and answers her with an amused, clear male voice: <d>[English] Let me guess. Another seagull?</d> She keeps quiet and responds with a broad grin, tilting her head slightly. He smiles back. The breeze moves their hair, sunlight glitters on the water, and the camera view stays still.
overall_soundscape:
One close male voice over the same gentle sound of water. A distant gull calls after the reply.
non_diegetic_music:
N/A
~~~

</details>

## 02 · Across the ice / 氷上の滑走

[![Across the ice / 氷上の滑走](media/v4/ice.webp)](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/ice.mp4)

[MP4 · 5 s · 1536 × 864](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/ice.mp4) · 1 × 5 s · Seed `231781` · Full Run

[Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors](https://huggingface.co/OliviaRossi/Minimax-H3-SingularityV3-x-10ErosMax-Ref2VA/blob/b1ffe8934a645a78b09271f6082681fd0544c2c7/Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors) · [pika_h3_flex_ref2va_v1_bf16.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/pika_h3_flex_ref2va_v1_bf16.safetensors)

[Reference R1 · alpine-skater.png](images/v4/alpine-skater.png)

<details>
<summary>Copy the full Timeline prompt / 入力したプロンプトを表示</summary>

~~~text
[Chunk 1]
[Shot 1] An athletic adult figure skater in a sapphire blue dress glides quickly to the right across a frozen alpine lake at dawn. In one continuous full-body tracking shot, she takes two strong skating strokes, shifts onto a smooth curved edge and extends her free leg straight behind her as her arms open wide. Her skirt flutters and tiny bright ice crystals scatter beneath her white skate. She balances gracefully on one blade, lifting her gaze to the mountains. The camera travels alongside her, keeping her entire figure and both skates in frame. The dark pines slide past against distant pink sunlit peaks. Brilliant, natural, crisp winter daylight. Real-time speed, no cuts.
overall_soundscape:
Clear sound of steel blades cutting ice with each stroke, fading into a smooth hiss with a soft wind over the lake. No speech.
non_diegetic_music:
N/A
~~~

</details>

## 03 · Blue wings / 青い蝶

[![Blue wings / 青い蝶](media/v4/wing.webp)](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/wing.mp4)

[MP4 · 5 s · 1536 × 864](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/wing.mp4) · 1 × 5 s · Seed `76454` · Full Run

[minimax_h3_fl2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors)

[First Image · blue-morpho.png](images/v4/blue-morpho.png)

<details>
<summary>Copy the full Timeline prompt / 入力したプロンプトを表示</summary>

~~~text
[Chunk 1]
[Shot 1] A single blue morpho butterfly balances on the tip of an adult's outstretched index finger in a tropical garden. A steady macro shot reveals fine black wing edges and shimmering cobalt scales. The butterfly gently opens and closes its wings in the warm sun. Its antennae move independently. Then it beats its wings more quickly, takes off from the stationary fingertip and floats up toward the left. The open hand stays still. A sparkling drop of water falls from a green leaf. Soft emerald foliage and amber flowers sway in a light breeze. One continuous nature documentary shot with realistic movement and fine detail.
overall_soundscape:
Soft rustling leaves, a single water droplet and a distant songbird. No speech.
non_diegetic_music:
N/A
~~~

</details>

## 04 · After the rain / 雨上がり

[![After the rain / 雨上がり](media/v4/lantern.webp)](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/lantern.mp4)

[MP4 · 15 s · 1280 × 736](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/lantern.mp4) · 3 × 5 s · Seed `480971022` · Full Run

[minimax_h3_fl2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors)

[First Image · after-the-rain.png](images/v4/after-the-rain.png)

<details>
<summary>Copy the full Timeline prompt / 入力したプロンプトを表示</summary>

~~~text
[Chunk 1]
[Shot 1] A continuous live-action shot at blue hour just after a summer rain. The same adult woman in a dark teal floral yukata stands beneath a single open red paper umbrella on the right. Warm lanterns reflect in the wet stones, the distant pagoda stays on the left. She is looking down the lane. A few drops roll off the rim of her umbrella. She hears a small wind chime and turns her head to meet the camera's gaze, a smile starting in her eyes. Her hand keeps the bamboo handle steady. She ends facing us, lips gently closed. Hold the close framing and the bright, clear dusk light.
overall_soundscape:
A few drops of water patter onto the stones, a single delicate glass wind chime sounds in the quiet lane. No speech.
non_diegetic_music:
N/A

[Chunk 2]
[Shot 1] Same continuous close shot. Already facing us, the woman smiles and says softly in a warm, natural Japanese voice: <d>[Japanese] ねえ、雨、やんだみたい。</d> Her face stays in clear view while she speaks. She closes her lips, then glances toward the lanterns to our left, turning her shoulders in that direction. The same hand holds the same red umbrella open over her shoulder. Her ivory hair ornament and loose strands catch the amber light. The camera gently pulls back to a waist-up view.
overall_soundscape:
One clear female voice in Japanese, occasional drops from the eaves and quiet outdoor air.
non_diegetic_music:
N/A

[Chunk 3]
[Shot 1] Her shoulders already turned toward the lanterns, she sets off down the same wet lane toward the pagoda. The camera glides behind her at walking pace, easing back into a wider rear view as she takes several small, even steps away. The red umbrella sways lightly with her steps. The dark teal floral fabric and ochre sash move with her. Orange lantern reflections glimmer on wet stones. Keep a single continuous shot, constant blue-hour light, and the same empty street.
overall_soundscape:
Soft measured footsteps on wet stone and drops of water from the eaves. Only the quiet sounds of the street.
non_diegetic_music:
N/A
~~~

</details>


<a id="dasiwa"></a>

## 05 · Give me a smile! / 写真家のひと言

[![The photographer raises her camera under a flower arch / 花のアーチの下でカメラを構える写真家](media/v4/dasiwa.webp)](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/dasiwa.mp4)

[MP4 · 5 s · 1536 × 864](https://cdn.jsdelivr.net/gh/ukr8b3g-cmyk/ComfyUI-H3-Continuum@5cbe961afd8785220b09199549a80dd9ac25175a/docs/media/v4/dasiwa.mp4) · 1 × 5 s · Seed `231781` · Full Run

[DaSiWa GXS3 v6](https://civitai.com/models/2877206?modelVersionId=3530508) · [Reference R1 / 参照画像](images/v4/harbor-photographer.png) · [Pika workflow / Pika版ZIP](../examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip)

Open a fresh copy of the skating workflow. In **01**, select `dasiwa_minimax_h3_ref2va_v6_GXS3_pruned_graviton_int8_convrot.safetensors` (regular version). Keep Pika H3 Flex Ref2VA at 1.0, Kitchen and the six LCM steps. In **02**, load the photographer as the only image and replace the whole prompt with the block below. Start a new Run. This clip uses the same woman as the harbor example in a different setting. The two clips use different prompts and casts, so they cannot establish which model is better.

氷上のPika版を新しく開き、**01** の拡散モデルを上記のDaSiWa GXS3 v6通常版に変更します。Pika H3 Flex Ref2VAは強度1.0、Kitchen、LCM・6ステップを維持します。**02** の画像は女性の写真1枚に替え、プロンプト全文を下の内容に置き換えて新規Runで実行します。港の男女2人の作例とは登場人物もプロンプトも異なるため、モデルの優劣を判定する比較には使えません。

<details>
<summary>Show the full prompt / 入力したプロンプトを表示</summary>

~~~text
subject_definitions:
<Subject 1> The adult photographer in <Picture 1>, dark bob, red coat, ivory sweater and a silver vintage camera on a strap.
summary:
[reference generation] A playful portrait in a sunlit garden, a photographer taking our picture.
[Chunk 1]
[Shot 1] One continuous cinematic medium close shot under an arch overflowing with pink bougainvillea in a walled garden. <Subject 1> turns toward the viewer with her camera at chest height, her short hair swinging. She smiles and says <d>[English] Give me a smile!</d> She raises the camera to her right eye with both hands, the silver lens pointing straight at us. Her right index finger presses the shutter with a single distinct click. She lowers the camera, revealing a delighted grin. A breeze lifts her hair. Soft afternoon backlight, natural skin texture, shallow depth of field, both hands in frame. A gentle camera push in, real time, no cuts.
overall_soundscape:
A clear, warm female voice close to the microphone, then one crisp mechanical shutter click. Faint rustling leaves in the garden.
non_diegetic_music:
N/A
~~~

</details>
