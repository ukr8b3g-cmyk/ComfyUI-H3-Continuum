# 4.0.0 — V4 workflows and reliable Take continuation

[English quick start](../README.md) · [日本語README](../README_JA.md) · [Model files and wiring](V4_WORKFLOWS.md) · [配線とモデル](V4_WORKFLOWS_JA.md)

**GitHub release.** This update focuses on protecting saved work and supporting the optional MiniMax H3 Accelerator. Registry submission remains on hold.

## What you can keep

Existing V3.9 and V3.8X2 workflows, Run names, saved Takes and Project Manager savepoints stay in place. The three new V4 examples use the same public nodes, including the Sampler labeled V3.9. The new number aligns the 4.x package with the V4 workflow family. No replacement of nodes, wiring changes to existing graphs or conversion of saved history is required.

To update, keep one copy of Continuum in `custom_nodes`. Restart ComfyUI and refresh the browser with **Ctrl+F5**. Reopen your existing graph to continue its Run. To try a new example, open it separately and use a fresh Run. Keep your original model, provider and prompt settings if you want to reuse an existing prefix.

## Reliability changes

- **Run history.** A temporary read failure now gets up to three attempts including the original read. Persistent errors stop that operation before it could overwrite committed history. A partial lock write can be cleaned up only when the process can verify its own record.
- **Review.** The seed reminder follows the connected seed source. A changing external seed can still prevent continuation. The local seed control remains relevant for an unconnected or bypassed source.
- **Memory.** An entry that cannot fit its cache budget is rejected before evicting valid entries. Stale weak references are pruned. The production RAM reserve is unchanged.
- **Compatibility.** The audited Kitchen INT8 path covers the Python 3.12 dataclass wrapper. Spectrum 0.2.30 and three audited KJ Preview Override combinations with the checked Core 0.50 preview path are recognized. Affected older Spectrum or QuantFunc configurations receive targeted diagnostics. No silent backend switch is made.
- **Accelerator.** Reuse checks include the audited provider implementation, preset and effective wrapper order. The provider is optional. A different implementation may be able to generate a video even when the Take cannot safely be reused. Unknown implementations remain unapproved for reuse. Older read-only Takes stay readable.

## V4 workflows

| V4 package | Inputs and model | Sampler |
| --- | --- | --- |
| [Standard](https://raw.githubusercontent.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/v4.0.0/examples/workflows/MiniMax_H3_Continuum_V4.zip) | One opening image, official FL2VA INT8, no LoRA | Euler, simple, 20 steps |
| [Singularity + Pika](https://raw.githubusercontent.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/v4.0.0/examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip) | One appearance reference, Singularity Raw Ref2VA INT8 and Pika H3 Flex Ref2VA v1 at 1.0 | LCM, Manual Sigmas, 6 steps |
| [Accelerator](https://raw.githubusercontent.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/v4.0.0/examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.zip) | Two character references, Singularity V3 × 10ErosMax **Raw** Ref2VA INT8 and a separate LightX2V Ref2V v1.1 LoRA at 1.0 | Euler, simple, 8 steps, Balanced |

Standard and Accelerator use `Review Each Chunk` at 704 × 416 for two five-second chunks. Pika renders the [skating shot](media/v4/ice.mp4) at 1536 × 864 in one five-second `Full Run`. All three use Timeline at 24 fps. ZIPs contain the graph and input pictures. [Get the weights separately](V4_WORKFLOWS.md).

## Stability checks on CPU

We tested whether completed work survives a failed attempt and whether a changed pipeline can reuse a Take by mistake. These are separate CPU checks with small tensors and simulated failures.

| Check | Observed result |
| --- | --- |
| A saved manifest becomes temporarily unreadable during continuation | The affected Runs kept their 1 and 3 visible Takes. Across eight storage cases the existing manifests, raw data and named savepoints stayed unchanged. |
| A process exits before or after the raw write | Recovery picked up at Chunk 2 or 3 as appropriate. A second writer could not take over an active lock. |
| Fifty combinations of provider settings and runtime state | All 12 unchanged or preview-buffer-only controls reused the prefix. All 38 incompatible cases were prevented from reusing it, including 14 changes to the cache policy, predictor or wrapper order previously missed. |
| The process restarts | All seven checked configurations reused the same first Take and resumed at Chunk 2. |
| An entry exceeds the cache budget | An attempted 9 MiB entry left all eight existing entries in an 8 MiB cache. Physical memory pressure can still lead to eviction. |

Four earlier graphs (V3.8X2, V3.9, Reference Inline and Turbo Sample) kept their connections and effective prompts through a Chrome save and reload. We substituted unavailable file selections in the test session. These checks covered loading and serialization of the old graphs. The GPU runs below used the V4 graphs.

## Standard and Accelerator · Chrome and GPU checks

The Standard and Accelerator graphs were opened in a dedicated Chrome session, saved and reopened. Their connections and prompts survived the round trip. On Windows with an RTX 5060 Ti 16 GB and Core 0.50.0, each graph completed a new two-Queue Run with an automatically assigned ID.

| Starting graph | Choice after the first five seconds | Result |
| --- | --- | --- |
| Standard | `Use it and continue` → Run | Kept the skater's first Take and sampled Chunk 2 once. |
| Accelerator | `Render History` → `Continue From Here` → Run | Kept the photographer's first Take and sampled the reply once. RefKVCache captured and replayed references in both chunks. |

Both finished with **240 frames and ten seconds of audio**. The first raw chunk, its manifest and the five-second MP4 kept the same SHA-256. The second Take points back to the first one. The overlapping video and audio latents were identical on both sides of the join. These checks cover continuity of the saved data. The model can still change details or add unintended sounds.

## GPU comparison before the version change

Windows, RTX 5060 Ti 16 GB, ComfyUI Core 0.50.0, Python 3.12.12, PyTorch 2.14.1+cu130. These runs used the dedicated compatibility build before the V4 examples were packaged. They are separate from the tests of the new ZIPs.

- Model `Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors`. This is the regular Raw model.
- LoRA `minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors`, loaded once at strength 1.0. Eight steps.
- Kitchen INT8 (comfy-kitchen 0.2.45), KJNodes 1.5.6 Preview Override with no preview VAE inputs and Tiny VAE set to `none`. Spectrum off. [Accelerator 1.1.0](https://github.com/skolastick/ComfyUI-MiniMaxH3-Accelerator/commit/9ced63c0434fd7acb5f5c2f359185148824c9907) removed or set to Balanced.

Three matched comparisons covered a single reference, two references and two different speakers. All six Runs completed both Queues. **Each second Queue reused the first Take and sampled only Chunk 2.** With the two character references, RefKVCache ran in both Balanced chunks. The question and reply played in order. Both variants showed a small brightness change at the join. RefKVCache may stay inactive for small inputs.

This is evidence of repeatable continuation in the tested setup. It does not establish a universal speedup, a minimum VRAM requirement, compatibility with all wrapper orders, or a fix for long-form drift. CPU checks of other presets and Spectrum combinations do not count as GPU validation.

## Additional render and regression checks

The [skating example](V4_SAMPLES.md) ran on an RTX 5060 Ti 16 GB using Singularity Raw and Pika, seed `231781`. The Pika graph packages those settings. The GPU run preceded packaging. Chrome preserved all 18 nodes, 24 links, the prompt, seed and sigma schedule after saving and reopening the Pika example. The download starts with fresh Run fields, basic diagnostics and live preview enabled. [Give me a smile!](V4_SAMPLES.md#dasiwa) used DaSiWa GXS3 v6 (regular INT8) with the same Pika LoRA and LCM schedule. It completed a single five-second run with a spoken line and shutter sound. The other three clips use official H3 weights, Kitchen INT8, 24 steps and no LoRA. The harbor uses Ref2VA and two review queues. The butterfly and the 15-second walk use FL2VA. Lighting, detail and audio may still drift across chunks.

On the dedicated Windows build, the CPU suite passed 2,519 tests with three skips and no failures. Two skips exclude a local-only Spectrum fixture from public profiles. The historical V3.5 workflow was absent from this checkout. Its socket test passed separately against the original published JSON. The standalone frontend run passed 281 cases in 7 scripts. The other 2 scripts also exited successfully. These results overlap with pytest and are counted separately.

Chrome played all five MP4s with audio on the local gallery page. The English and Japanese README previews were checked locally at 390 and 1360 pixels. GitHub rendering and Registry installation were outside this check.

## 日本語

**GitHub公開版です。** 今回の中心はTake履歴の保護とMiniMax H3 Acceleratorへの対応です。Registryへの再送信は保留しています。 V4は4.x用のワークフロー名です。登録済み12ノード、Sampler V3.9の表示名、入力順、Run Storage、State／Session、Sampling v6とGraph v4は維持します。以前のワークフロー、Take、保存点を変換する必要はありません。導入後はComfyUIを再起動し、ブラウザーを **Ctrl+F5** で更新してください。既存Runの続きには元のグラフを、新しい作例の確認には別のRunを使います。

### 今回の改善

- **履歴を保護。** 一時的な読み取りエラーは初回を含め最大3回確認します。読み取れない場合は保存済み履歴を書き換える前に停止します。途中で書き込みに失敗したロックは、自分が作った記録だと確認できる場合だけ片付けます。
- **Reviewとメモリ。** 外部シードが有効ならその接続に合わせて案内します。実際のシードと生成条件の照合は残ります。キャッシュ上限を超える項目で既存データを追い出さず、不要な弱参照を整理します。RAMの安全余裕は変更していません。
- **外部ノード。** Python 3.12のKitchen INT8、Spectrum 0.2.30、Core 0.50の確認済み経路とKJ Preview Overrideの3構成に対応しました。旧SpectrumやQuantFuncの一部構成には注意点を表示します。自動で別のバックエンドに切り替えません。
- **Accelerator。** 確認済みの実装、プリセット、ラッパーの適用順を照合します。未知の実装は引き続き再利用を許可しません。以前に読み取り専用だったTakeもそのまま残ります。

### CPUで確認した失敗時の動作と再利用判定

小さなテンソルと意図的なエラーを使い、失敗した試行が既存の履歴に及ぼす影響と、条件が変わったTakeを誤って再利用しないことを確認しました。

| 確認した状況 | 結果 |
| --- | --- |
| 継続準備中に保存記録が一時的に読めない | 影響を受けていた2つのRunで、元の1件と3件がそれぞれ履歴に残りました。保存試験8ケースで既存の記録、rawデータ、名前付き保存点を維持しました。 |
| raw保存の直前・直後にプロセスが停止 | 保存状況に応じてChunk 2または3から復帰しました。別の処理が使用中のロックは取得できませんでした。 |
| 外部ノードの設定と実行状態を変えた50ケース | 同じ条件またはプレビュー用バッファだけが異なる12件で再利用に成功。条件の異なる38件はすべて再利用を拒否しました。これまで見逃したキャッシュ方針・予測処理・適用順の変更14件を含みます。 |
| 別プロセスでの再開 | 7構成すべてで最初のTakeを再利用してChunk 2へ進みました。 |
| キャッシュ容量を超える項目を追加 | 8 MiBの枠に9 MiBの項目を渡しても、保存済みの8件が残りました。実際に空きRAMが不足する場合は引き続きキャッシュが解放されます。 |

旧作例4本（V3.8X2、V3.9、Reference Inline、Turbo Sample）も、Chromeで保存・再読込後に接続と実行用プロンプトが一致しました。手元にないファイルの選択だけを検証中のグラフ上で変更しています。旧作例の確認範囲は読み込みと保存です。以下の実機生成にはV4を使用しました。

### 標準版とAccelerator版のChrome・GPU検証

専用のChromeで2つのグラフを開き、保存・再読込後も接続とプロンプトが一致することを確認しました。Windows、RTX 5060 Ti 16 GB、Core 0.50.0で、Run Nameを空欄にしたまま各作例を新規Runで実行しました。

| 作例 | 最初の5秒を確認した後の操作 | 結果 |
| --- | --- | --- |
| 標準版 | `Use it and continue` → Run | スケーターの最初のTakeを保持し、Chunk 2だけを1回生成。 |
| Accelerator版 | `Render History` → `Continue From Here` → Run | 撮影者の質問を保持し、相手の返答を1回生成。両チャンクでRefKVCacheの記録と再利用が作動。 |

**どちらも10秒・240フレーム、音声も10秒です。** 最初のチャンクの保存データ、管理記録、5秒のMP4はSHA-256が変わらず、後半のTakeから前半のTakeへの参照も確認できました。継ぎ目で引き継ぐ映像・音声のlatentは完全に一致しました。生成内容には意図しない音や見た目の変化が生じることがあります。

### 作例の整備前に行ったGPU比較

V4作例の整備前に、RTX 5060 Ti 16 GBとCore 0.50.0でAcceleratorなしとBalancedを比較しました。通常版のSingularity V3 × 10ErosMax Raw Ref2VA INT8に、別のLightX2V Ref2V v1.1 LoRAを強度1.0で1回適用しました。8ステップ、Kitchen INT8、KJ Preview Overrideを併用し、Spectrumは無効です。実ファイル名は上のGPU比較欄に記載しています。

参照1枚、参照2枚、人物2人の会話の計3組、6 Run・12 Queueが完了しました。いずれも **2回目は保存済みのChunk 1を保持し、Chunk 2だけを新たに生成**しました。人物2人の会話では、Balancedの両チャンクでRefKVCacheが作動し、質問と返答の順も確認しました。両条件とも境界にわずかな明るさの変化がありました。参照量が少ないとRefKVCacheが作動しない場合があります。

この結果の対象は検証した構成での継続です。すべてのプリセット、必要VRAM、速度向上率、長尺の暗化防止までは保証しません。CPUだけで確認した組み合わせはGPU実績に含めていません。

### 追加の生成と回帰試験

[氷上の作例](V4_SAMPLES.md)はSingularity RawとPika H3 Flex Ref2VAを使用し、RTX 5060 Ti 16 GBで1536 × 864・5秒・24fps、固定シード `231781`、LCM・6ステップで生成しました。Pika版はこの実機生成後に同じ生成条件を配布用にまとめたものです。Chromeで保存・再読込後も18ノードと24接続、プロンプト、シード、シグマ列を維持しました。配布版のRun欄は空で、診断はBasic、プレビューはオンです。[写真家のひと言](V4_SAMPLES.md#dasiwa)はDaSiWa GXS3 v6通常版INT8と同じPika・LCM設定で、台詞とシャッター音を含む5秒を1回生成しました。残る3本は公式H3、Kitchen INT8、24ステップ、LoRAなしです。港はRef2VAで2回に分け、「雨上がり」はFL2VAで5秒ずつ3区間を一度に生成しました。長尺での明るさや質感、音の変化は引き続き起こり得ます。

Windowsの専用環境でCPU試験は2,519件成功、3件スキップ、失敗0件。スキップのうち2件はローカル版Spectrum専用の試験を公開版に適用しない条件です。残る1件は配布物に含まれないV3.5の旧作例で、当時の公開JSONを使った接続試験には別途合格しました。JavaScriptは7本で281ケースが成功し、個別件数を列挙しない2本も正常終了しました。pytestと重なるため合算していません。

Chromeのローカル再生ページでMP4全5本の映像と音声を確認し、英日READMEのプレビューは幅390pxと1360pxで確認しました。GitHub本番の表示とRegistryからのインストールは未検証です。

## Tested files / 検証に使ったファイル

<details>
<summary>Model, VAE and LoRA checksums / モデル・VAE・LoRAのSHA-256一覧</summary>

These files cover the three workflow ZIPs and official H3 gallery weights. The additional [DaSiWa checkpoint](V4_SAMPLES.md#dasiwa) is listed separately. Use the [workflow guide](V4_WORKFLOWS.md) to select the files for yours.

3つのワークフローと公式H3作例のファイルです。追加の[DaSiWaモデル](V4_SAMPLES.md#dasiwa)は作例ページに記載しています。同名ファイルの取り違えを避けるため、SHA-256で照合できます。必要なファイルは[使うワークフロー](V4_WORKFLOWS_JA.md)によって異なります。特に映像VAEには同名の別ファイルがあり、ここではKijai版を使用しました。

| Use / 用途 | File / ファイル | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Standard · FL2VA | [minimax_h3_fl2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | 20,970,379,616 | `e889202c41dafb67b10d67b97f0d8541508036a6090af23425a5c2615d03c47a` |
| Gallery · Ref2VA | [minimax_h3_ref2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | 20,970,379,616 | `9255f52b6677845ad238f20dfaafa94727053694127ab7f255c048f0f9365779` |
| Text encoder | [qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | 15,687,142,551 | `35a88d51044231fe332301d7a62aa81e3f2cba62febeb446e2c1e3e0ef76f2c6` |
| Audio VAE | [minimax_h3_audio_vae_fp32.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/vae/minimax_h3_audio_vae_fp32.safetensors) | 605,254,808 | `8e505d95dd1561d47abd43d4238fd40d9bb1ae9e147ed0a4cba778d76ae4db48` |
| Video VAE | [minimax_h3_video_vae_int8_convrot.safetensors](https://huggingface.co/Kijai/MiniMax-H3-experimental/blob/43680538b2fc75274b1852b41b1e9cc7956b5dfb/minimax_h3_video_vae_int8_convrot.safetensors) | 3,171,670,912 | `9bb2d96f218c76babd85e0611b85ca8fb330a90546c01a0005e8a58a59593410` |
| Pika / Accelerator · Raw | [Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors](https://huggingface.co/OliviaRossi/Minimax-H3-SingularityV3-x-10ErosMax-Ref2VA/blob/b1ffe8934a645a78b09271f6082681fd0544c2c7/Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors) | 21,054,892,664 | `0935e5a57b5a16b61e14d752dd8cda52c722db056d2a25be1f07cdbae1ae37d8` |
| Accelerator · LoRA | [minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors](https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors) | 1,956,193,000 | `e56863a7524e0300729cbb7b64cc8b548d90698c1abbf7d83898b0122fbe1e81` |
| Pika · LoRA | [pika_h3_flex_ref2va_v1_bf16.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/pika_h3_flex_ref2va_v1_bf16.safetensors) | 1,956,172,304 | `de3745ceb7d8d5c20898dd8fa3a05f1c0b00089ccd55297b2a8bab95c766b0e0` |

</details>
