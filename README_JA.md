# ComfyUI-H3-Continuum 4.0.1 — V4

[English](README.md) · [本体ZIP](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/releases/download/v4.0.1/ComfyUI-H3-Continuum-v4.0.1.zip) · [導入とモデル](docs/V4_WORKFLOWS_JA.md) · [リリースノート](docs/RELEASE_NOTES_V401.md) · [以前のワークフロー](docs/PREVIOUS_VERSIONS.md)

**気に入った最初の5秒を残して、続きを何度でも試せます。** MiniMax H3の動画を短い区間（チャンク）に分け、映像と音声を確認しながらつなげます。各区間で生成した候補を「Take」と呼びます。

**4.0.1の変更点**　Run Storageのファイル名を短縮し、生成前の保存先確認とエラー表示を改善しました。既存のRunとTakeは維持します。

**4.0.0の変更点**　保存履歴を読み込めないときの上書きを防ぎ、外部シードやKitchen、Spectrum、KJを使った継続処理を改善しました。MiniMax H3 Acceleratorも任意で使えます。
## 氷上の5秒を作る

**音声付きで見るには**、下の動画で ▶ を押し、プレイヤーのスピーカーアイコンでミュートを解除してください。

https://github.com/user-attachments/assets/3301a0ed-450c-4c5a-8b79-c2b6b6faf8a0

[この作例のZIP](examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip) · [プロンプトと生成条件](docs/V4_SAMPLES.md)

氷を蹴る瞬間から、両腕を広げて片足で滑るまでを横から追います。1枚の写真を人物の参照に使い、**Singularity V3 × 10ErosMax Raw ＋ Pika H3 Flex Ref2VA** で5秒を一度に生成しました。

## V4のワークフローを選ぶ

**[軽量版3本をまとめてダウンロード](examples/MiniMax_H3_Continuum_V4_Light.zip)**（約359 KiB）。標準版は画像不要です。Pika版とAccelerator版は同じWebPを1枚だけ使います。

| やりたいこと | ワークフローと参照画像 | 最初の設定 |
| --- | --- | --- |
| 文章だけで始める | **[標準版 ZIP](examples/workflows/MiniMax_H3_Continuum_V4.zip)** · [JSON](examples/workflows/MiniMax_H3_Continuum_V4.json) | 画像不要。公式FL2VA、LoRAなし、512 × 288、20ステップ。5秒ごとに確認。 |
| 氷上の滑走を試す | **[Singularity ＋ Pika 版 ZIP](examples/workflows/MiniMax_H3_Continuum_V4_Pika.zip)** · [JSON](examples/workflows/MiniMax_H3_Continuum_V4_Pika.json) | 人物の参照画像1枚。LCM・6ステップ、1536 × 864。Runを1回 |
| 参照画像1枚で続きを作る | **[Accelerator版 ZIP](examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.zip)** · [JSON](examples/workflows/MiniMax_H3_Continuum_V4_Accelerator.json) | Singularity＋LightX2V、704 × 416、8ステップ、5秒×2。KJNodesとAcceleratorが必要です。 |

1. [導入手順とモデル一覧](docs/V4_WORKFLOWS_JA.md)で、選んだ版のモデルと共通の3ファイルを確認します。ZIPには画像とJSONが入っています。モデルは別途用意します。
2. 標準版はJSONだけで始められます。Pika版とAccelerator版は共通の画像 `input/alpine-skater.webp` を一度だけ `ComfyUI/input/` に置きます。JSONを新しいキャンバスにドロップしてください。
3. ローダーを確認し **Run** を押します。Pika版は1回で完成です。標準版とAccelerator版は、最初の5秒を確認し、Samplerで **Use it and continue** を選んでからもう一度 **Run** を押します。

**更新する方へ**　従来のワークフローとTakeをそのまま使えます。V4は4.x用の作例名です。画面のSamplerとReference Imagesは互換性のため **V3.9** 表記のままです。更新後はComfyUIを再起動し、ブラウザーを **Ctrl+F5** で更新してください。

## 写真家のひと言 · 5秒

https://github.com/user-attachments/assets/3129c203-fc4d-4557-bda5-4120ae45836d

[参照画像とプロンプト](docs/V4_SAMPLES.md#dasiwa)

「Give me a smile!」と声をかけ、カメラを構えて撮影し、もう一度こちらに笑顔を向けます。港の作例から女性の写真だけを使い、花のアーチの下に場面を移しました。モデルは **DaSiWa GXS3 v6 通常版**、LoRAは **Pika H3 Flex Ref2VA** です。氷上と同じ6ステップで、新しく5秒を生成しました。

## 会話と小さな動きで見る作例

### 港での会話 · 5秒 × 2

https://github.com/user-attachments/assets/da86dd62-76e6-4052-b8c1-538953b549c2

### 青い蝶 · 5秒

https://github.com/user-attachments/assets/888d67d5-e701-424c-866f-8a215d213ef5

港は公式Ref2VA、蝶と後半の「雨上がり」は公式FL2VAで、いずれもLoRAなしです。

## 5秒ずつ確認して10秒の動画を作る

1. **最初に後半まで書きます。** 標準版のグループ **02** にある **Text (Multiline)** が、Samplerの **Sequence Prompt** につながっています。形式は `Timeline` を選び、チャンクの見出しはそれぞれ独立した行にします。
2. **前半を生成します。** **03** で `Chunks` は2、`Seconds per Chunk` は5、`Total Length` は10秒です。`Run` は `Review Each Chunk`、`Progress` は `On — Resume and Takes available`、`Control After Generate` は `fixed` にします。`Ready to Queue` が出たらComfyUIの **Run**（`Queue`）を押します。
3. **気に入った前半を残します。** 最初の5秒を見て、Samplerの `Use it and continue` を選び、もう一度 **Run** を押します。文章も設定も変えません。Chunk 1を再利用してChunk 2だけが新しく生成され、10秒のMP4が `ComfyUI/output/video/` に保存されます。

![Use it and continue にチェックが付き、次の操作を選んだ状態。Runを押すと開始します。](docs/images/v4/continue-selected.png)

チェックが付いた時点では、次の操作を選んだところです。ここで **Run** を押してください。`Saved sequence is complete` と表示されたら、2チャンクとも保存されています。

たとえば「氷上を滑り出し、片脚を後ろに上げる」という一文を、次のように分けます。Chunk 2は**すでに滑っている姿勢から**始めるのがポイントです。

```text
[Chunk 1]
The skater pushes off twice and settles into a long glide to the right.
Her arms are outstretched. The camera tracks beside her.

[Chunk 2]
Still gliding to the right, she lifts her free leg behind her.
She holds the pose as the same camera follows.
```

チャンク番号や秒数で指定するときは `Timeline`、`---` だけの行で区切るときは `List`、同じ文章を繰り返すときは `Fixed` です。[3種類のテンプレートと会話例](docs/PROMPT_EXAMPLES_JA.md) · [H3用プロンプトスキル](write-h3-v39-reference-prompts.zip)

## 15秒を一度に作る

**雨上がり · 15秒** · [使用画像と3区間のプロンプト](docs/V4_SAMPLES.md)

https://github.com/user-attachments/assets/c290381b-4694-459c-a697-c9cfbfc99d3b

<details>
<summary>再生できない場合の無音プレビューとオリジナルMP4</summary>

元のMP4 · [氷上](docs/media/v4/ice.mp4) · [写真家](docs/media/v4/dasiwa.mp4) · [港](docs/media/v4/harbor.mp4) · [蝶](docs/media/v4/wing.mp4) · [雨上がり](docs/media/v4/lantern.mp4)

![朝の湖で、スケーターが氷を蹴り、腕を広げて片足で滑る](docs/media/v4/ice.webp)

![花のアーチの下で写真家が振り向き、カメラを構える](docs/media/v4/dasiwa.webp)

![港でカメラを持つ女性が話しかけ、男性が答える](docs/media/v4/harbor.webp)

![指先の青い蝶が羽を広げる](docs/media/v4/wing.webp)

![赤い和傘を持つ女性と、雨上がりの石畳の道](docs/media/v4/lantern.webp)

</details>

女性がこちらを向き、「ねえ、雨やんだみたい」と話し、振り返って石畳の道を歩き出します。区間のつなぎ目は約5.17秒と10.13秒です。

同じ設定を試すには、標準版を別のグラフとして開き、未使用のRun Nameで始めます。`Chunks` を3、`Seconds per Chunk` を5、`Run` を `Full Run` に設定します。3区間の指示をすべて書いてから、ComfyUIの **Run** を1回押します。作例は1280×736、24ステップ、LoRAなしで1本だけ生成しました。

## 続ける・やり直す・履歴に戻る

| Samplerの操作 | できること |
| --- | --- |
| `Try this chunk again` | それまでに採用した区間を残して、今の区間をもう一度生成します。 |
| `Use it and finish the rest` | 今のTakeを採用して残りをまとめて生成します。 |
| `Render History` → `Continue From Here` | 保存済みTakeを選び、そこから別の続きを作ります。選択後に **Run** を押します。 |
| `Use This Take` | 保存済みの候補を選びます。必要に応じてデコードと保存が行われます。 |
| `Back to Settings` / `Return to Review` | 生成せずに設定画面とReviewを行き来します。 |

気に入ったTakeに名前を付けて残すには、[Project / Take Manager](docs/TAKE_WALKTHROUGH_JA.md) を有効にします。管理パネルが開き、グラフのノード数は変わりません。無効のままでもReviewを使えます。

## 困ったとき

- **同じ動作を繰り返す。** 1回目から2つの見出しを同じ文章に入れ、後半は前半の終了姿勢から次の動作を書きます。`Regenerate From` は `Auto` を確認します。
- **Takeが読み取り専用になる。** Render Historyの理由を確認してください。元のTakeは残し、新しいRunで標準版を試すか、[プレビューの接続](docs/V4_WORKFLOWS_JA.md)を確認します。既に再利用不可のTakeは、更新しても自動で再利用可能にはなりません。
- **保存できない。** `output/h3_continuum/runs/` の空き容量とアクセス権を確認します。一時ストレージとは別の場所です。元のドライブが使えることを確認してから再試行してください。 Windowsで `os error 3` が出る場合は、新しいRunで短いRun Nameを指定するか、出力先を短いパスにしてください。既存Takeは削除しないでください。修正版は生成前に実際の保存先を確認し、失敗時にパスを表示します。
- **後半ほど暗くなる。** 明るさの変化、台詞の抜け、細部の劣化が起きることがあります。次へ進む前に継ぎ目を確認し、気になる区間は別のTakeを試してください。

[導入・配線の詳細](docs/V4_WORKFLOWS_JA.md) · [参照画像](docs/V39_REFERENCE_INLINE.md) · [Second Pass](docs/SECOND_PASS_GUIDE_JA.md) · [不具合の報告](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/issues)

[MITライセンス](LICENSE) · [外部コンポーネントの表記](THIRD_PARTY_NOTICES.md)。モデルや拡張機能には各配布元の利用条件が適用されます。
