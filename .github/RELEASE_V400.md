## H3 Continuum 4.0.0

**Keep the first Take and continue from it.** This update protects saved history when a Run cannot be read, improves Review with external seed inputs and adds support for the optional MiniMax H3 Accelerator.

[Download Continuum 4.0.0](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/releases/download/v4.0.0/ComfyUI-H3-Continuum-v4.0.0.zip) · [Setup and model files](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.0/docs/V4_WORKFLOWS.md) · [Test details and limitations](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.0/docs/RELEASE_NOTES_V400.md)

### Choose a V4 workflow

| Workflow | What it does |
| --- | --- |
| [Standard](https://raw.githubusercontent.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/v4.0.0/examples/workflows/MiniMax_H3_Continuum_V4.zip) | Animate an opening frame with official FL2VA. Review five seconds at a time. No LoRA required. |
| [Singularity + Pika](https://raw.githubusercontent.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/v4.0.0/examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip) | Render the five-second skating shot with one reference and six LCM steps. |
| [Accelerator](https://raw.githubusercontent.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/v4.0.0/examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.zip) | Use two portraits with Singularity Raw, LightX2V, KJNodes and Accelerator. |

Each ZIP contains its JSON and input pictures. Download the weights separately. Existing workflows and Takes need no migration. Keep your original graph for existing Runs. Restart ComfyUI and press **Ctrl+F5** after updating.

On an RTX 5060 Ti 16 GB, both Accelerator OFF and Balanced kept Chunk 1 and generated only Chunk 2. Reuse checks cover specific versions of Kitchen INT8, Spectrum and KJ Preview Override. Older read-only Takes stay read-only.

## 日本語

**保存済みのTakeを守り、続きを生成しやすくしました。** Runを一時的に読み込めないときは再試行し、履歴を空のデータで上書きするのを防ぎます。外部シードを使うReviewと、確認済みのKitchen INT8、Spectrum、KJ Preview Overrideへの対応も改善しました。

MiniMax H3 Acceleratorは任意です。RTX 5060 Ti 16 GBで、AcceleratorなしとBalancedの両方でChunk 1を保持し、Chunk 2だけを生成できることを確認しました。

V4作例は標準版、Singularity＋Pika版、Accelerator版の3本です。既存のワークフローとTakeはそのまま使えます。画面のSampler V3.9は従来名です。更新後にComfyUIを再起動し、ブラウザーを **Ctrl+F5** で更新してください。以前の読み取り専用Takeは自動では再利用可能になりません。

[日本語README](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.0/README_JA.md) · [導入とモデル一覧](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.0/docs/V4_WORKFLOWS_JA.md) · [全5作例とプロンプト](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.0/docs/V4_SAMPLES.md) · [検証結果](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.0/docs/RELEASE_NOTES_V400.md) · [旧版](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.0/docs/PREVIOUS_VERSIONS.md)
