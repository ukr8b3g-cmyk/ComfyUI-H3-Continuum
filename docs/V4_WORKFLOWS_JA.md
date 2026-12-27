# V4ワークフローの導入と配線

[クイックスタート](../README_JA.md) · [English](V4_WORKFLOWS.md) · [以前のワークフロー](PREVIOUS_VERSIONS.md)

**氷上の動画と同じ条件で5秒を作るならPika版、1枚の絵から続きを作るなら標準版**を選びます。2人の写真を別々に指定する場合は、追加作例のAccelerator版を使えます。

## 1. ノードを用意する

1. MiniMax H3と使用する量子化形式に対応するComfyUIを用意します。今回の検証はCore 0.50.0です。**Load CLIP** のtypeに `minimax` があることを確認します。
2. Continuumのフォルダーは `ComfyUI/custom_nodes/ComfyUI-H3-Continuum/` に1つだけ置きます。直下に `__init__.py`、`version.py`、`web/` があることを確認してください。旧版のバックアップは `custom_nodes` の外へ置きます。標準版とPika版でContinuum専用の追加pipパッケージは不要です。
3. Accelerator版では [KJNodes](https://github.com/kijai/ComfyUI-KJNodes) と [MiniMax H3 Accelerator](https://github.com/skolastick/ComfyUI-MiniMaxH3-Accelerator) も導入します。**Model Attention Backend** で `comfy kitchen attention` を選べる環境が必要です。検証にはKJNodes 1.5.6、[Accelerator 1.1.0](https://github.com/skolastick/ComfyUI-MiniMaxH3-Accelerator/commit/9ced63c0434fd7acb5f5c2f359185148824c9907)、comfy-kitchen 0.2.45を使用しました。今回の2本にSpectrum、SageAttentionは不要です。
4. 下表のモデルを配置し、ComfyUIを完全に再起動します。ブラウザーも **Ctrl+F5** で更新します。起動ログで `H3 Continuum 4.0.0 loaded` を確認してください。

## 2. モデルを選ぶ

表の**共通3ファイル**に、使うワークフローの分だけ追加します。リンク先は配布元のファイルページです。作例ZIPにモデルの重みは含みません。 **Pika版でもCLIP・映像VAE・音声VAEは残してください。** 標準版のFL2VA拡散モデルはPika版では使いません。

|  | ファイル | ComfyUIからの相対パス |
| --- | --- | --- |
| 標準 · FL2VA | [minimax_h3_fl2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | `models/diffusion_models/minimax/` |
| Pika / Accelerator · Ref2VA | [Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors](https://huggingface.co/OliviaRossi/Minimax-H3-SingularityV3-x-10ErosMax-Ref2VA/blob/b1ffe8934a645a78b09271f6082681fd0544c2c7/Minimax-h3_SingularityV3_x_10ErosMaxRaw_ref2va_pruned_int8_convrot.safetensors) | `models/diffusion_models/minimax/` |
| Pika · LoRA | [pika_h3_flex_ref2va_v1_bf16.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/pika_h3_flex_ref2va_v1_bf16.safetensors) | `models/loras/minimax/` |
| Accelerator · LoRA | [minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors](https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors) | `models/loras/minimax/` |
| 共通 · CLIP | [qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | `models/text_encoders/` |
| 共通 · Video VAE | [minimax_h3_video_vae_int8_convrot.safetensors](https://huggingface.co/Kijai/MiniMax-H3-experimental/blob/43680538b2fc75274b1852b41b1e9cc7956b5dfb/minimax_h3_video_vae_int8_convrot.safetensors) | `models/vae/` |
| 共通 · Audio VAE | [minimax_h3_audio_vae_fp32.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e/vae/minimax_h3_audio_vae_fp32.safetensors) | `models/vae/` |

**映像VAEは同名のファイルがあります。** 全作例の実機テストではKijai版（3,171,670,912バイト、SHA-256の先頭 `9bb2d96f218c`）を使いました。Comfy-Orgの同名ファイルは内容が異なります。今の環境で使っているVAEは上書きせず、別フォルダーに分けてローダーで選択してください。

**Load CLIP → type** は `minimax` です。共有モデルフォルダーなど、表と異なる場所に配置済みの場合は各ローダーで手元のファイルを選び直します。同じモデルを重複して置く必要はありません。量子化形式への対応はGPUとCoreの構成によって異なります。

## 3. 作例を開く

片方のZIPを展開し、`input/` 内の画像を `ComfyUI/input/` に置きます。JSONを新しいキャンバスへドラッグしてください。画像は **Load Image → choose file to upload** からも選べます。JSONだけを入手した場合は、以下の画像リンクも利用できます。自分の画像を使うときは最初の生成前に差し替えます。

### Pika版 · 氷上の5秒を一度に作る

[Singularity ＋ Pika ZIP](../examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip) · [JSON](../examples/workflows/MiniMax_H3_Continuum_V4_Pika.json) · [参照画像](images/v4/alpine-skater.png) · [生成結果](media/v4/ice.mp4)

1. **01** で通常版のSingularity Raw Ref2VAとPika H3 Flex **Ref2VA**（強度1.0）を選びます。Turbo焼き込み版、FL2VA用LoRA、LightX2Vは使いません。KJNodesとAcceleratorは不要です。
2. **02** のスケーターの画像を **03** の `reference_image_1` に渡します。人物の外見を指定する使い方なので、最初のフレームの構図は写真から変わることがあります。
3. **04** は `Full Run`、1チャンク・5秒、1536 × 864、24fps、固定シード `231781` です。ComfyUIの **Run** を1回押します。**06** の動画を確認します。次のチャンクを待つ操作はありません。

**LCMの6ステップ**は、Manual Sigmasに終点の0を含めた次の7値で指定しています。MODELはLoRA、Kitchen、Samplerの順につながります。Manual SigmasはMODEL入力を使いません。

~~~text
1.0, 0.972973, 0.923077, 0.8, 0.571429, 0.333333, 0.0
~~~

### 標準版 · 最初の1枚から動かす

[標準版 ZIP](../examples/workflows/MiniMax_H3_Continuum_V4.zip) · [JSON](../examples/workflows/MiniMax_H3_Continuum_V4.json) · [スケーターの画像](images/v4/alpine-skater.png)

![FL2VAの読み込みからReview、デコード、動画保存までの標準ワークフロー](images/v4/standard-overview.png)

- **01** で公式FL2VAを読み込みます。**02** の画像を `first_frame`、全チャンクの文章を `Sequence Prompt` へ渡します。**03** が生成とReviewを行うSamplerです。
- **04** は映像と音声のデコードと仕上げ、**05** はMP4保存とレポートです。映像VAEと音声VAEは別々に接続します。
- 20ステップ、Euler、simple、LoRAなし、Decode Cache HelperはAutoです。最初の画像から動き始め、後半は生成済みの動きを引き継ぎます。

### Accelerator版 · 2人の外見を別々の画像で指定する

[Accelerator版 ZIP](../examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.zip) · [JSON](../examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.json) · [撮影者 / R1](images/v4/harbor-photographer.png) · [旅行者 / R2](images/v4/harbor-traveler.png)

![Accelerator版のモデル経路と2枚の参照画像、Review、動画保存](images/v4/accelerator-overview.png)

**01** は通常版の **Raw Ref2VA** を読み込みます。LightX2V Ref2V v1.1 LoRAを**強度1.0で1回だけ**適用し、この組み合わせで8ステップにしています。高速化LoRAを焼き込んだTurboFusion版は別構成です。

| モデルの接続 | 参照画像の接続 |
| --- | --- |
| ![モデル、LoRA、KJプレビュー、Kitchen、Balancedの順に接続](images/v4/accelerator-model.png) | ![2人の画像をReference ImagesからSamplerへ渡す](images/v4/accelerator-pair.png) |
| 最終MODEL出力を **BasicSchedulerとSamplerの両方** へ渡します。 | `@R1` は撮影者、`@R2` は旅行者です。 |

- **Model Preview Override** はMODEL経路に置き、`tiny_vae` は `none`、このノードの `vae` と `audio_vae` は未接続にします。SamplerとDecode Cache HelperのVAE接続は残します。
- `comfy kitchen attention` と `Balanced` を選びます。**02** はテキストとVAE、**03** は2枚の参照画像です。**Reference Images → All chunks** を使い、両方のチャンクに同じ2人の外見を指定します。SamplerのFirst Imageは空欄です。
- **04** がSampler、**05** と **06** がデコード・仕上げ・保存です。検証構成ではDecode Cache HelperはOffです。Accelerator内部のRefKVCacheは別の機能で、参照量が少ないと作動しないことがあります。
- 切り分けるときは作例のコピーでAcceleratorをバイパスし、**新しいRun**を始めます。両方のMODEL接続をそろえてください。途中でノードやプリセットを変えると、保存済みの前半を再利用できなくなる場合があります。

## 4. 10秒まで仕上げる（標準版・Accelerator版）

`Run → Review Each Chunk`、シード固定、`Progress → On — Resume and Takes available` を確認します。2チャンク分の文章を最初に入れてから **Run** を押します。Run Nameは空欄なら自動採番されます。名前を付けるときは未使用の名前にします。読み込んだ後に自分用のワークフローを保存しておくと、同じRunに戻れます。

### いま生成したTakeを使う

最初の5秒を見て、Samplerの **Use it and continue** を選びます。チェックが付いたら、ComfyUIの **Run** を押してください。前半と後半の文章、シードはそのままです。

![Use it and continue にチェックが付き、次の操作を選んだ状態](images/v4/continue-selected.png)

### 履歴からTakeを選ぶ

**Render History** を開きます。候補が複数ある場合は **Previous Take** と **Next Take** で探し、使いたい候補で **Continue From Here** を押します。**Next Queue** の行で対象を確かめてから **Run** を押してください。履歴を眺めただけでは次の実行対象は変わりません。

![Next Queue の行に、最初のTakeを保持して続ける操作が表示された状態](images/v4/history-continue.png)

### 完成を確認する

標準版とAccelerator版では、2回目に前半を再利用し、後半だけを生成します。**Saved sequence is complete** と表示されたら、`ComfyUI/output/video/` で10秒の完成版を確認してください。最初に確認した5秒のMP4も残ります。

![Samplerに完了表示が出て、Render History に2件のTakeがある状態](images/v4/sequence-complete.png)

別作品は元の作例を改めて開くか、別のRun Nameで始めてください。異なる作品でRun Nameを共有すると履歴が混ざります。`output/h3_continuum/runs/` はTakeの保存先です。一時ストレージの設定を変えてもここは移動しません。

[プロンプトの作例](PROMPT_EXAMPLES_JA.md) · [名前付き保存点](TAKE_WALKTHROUGH_JA.md) · [Second Pass](SECOND_PASS_GUIDE_JA.md) · [検証範囲](RELEASE_NOTES_V400.md)
