# 1本の動画を続きのある動作に分ける

[日本語README](../README_JA.md) · [English](PROMPT_EXAMPLES.md)

## クイックスタート — チャンクごとに違うプロンプトを使う

最初の実行前に、すべてのチャンクの指示を **Sequence Prompt** に書きます。以下は **Chunks = 2**、**Seconds per Chunk = 5** の例です。3形式のうち1つを選んでください。

REF2VAのテンプレートは **hatt2** さんの提案をもとにしています。必要な項目だけ記入してください。

### 1. チャンク番号 — `Prompt Format = Timeline`

見出しは単独の行に置きます。最初の見出しより前の文章は全チャンクに共通です。

**テンプレート**

```text
subject_definitions:
summary:
retention_analysis: [reference generation]
detailed_description:
overall_soundscape:
non_diegetic_music:

[Chunk 1]
Describe the first action here.

[Chunk 2]
Describe what happens next here.
```

**記入例**

```text
subject_definitions: The woman in the reference image.
retention_analysis: [reference generation] Keep her face and red coat.
overall_soundscape: Soft wind and flowing water.

[Chunk 1]
She walks to the railing and rests her hand on it.

[Chunk 2]
With her hand still on the railing, she turns to look at the river.
```

#### やりたいことを一文で書き、2チャンクにつなげる

**作りたい場面：**「画面左のミナが右手でテーブルに鍵を置き、画面右のケンに『ここに置くね』と言う。そのあと、ケンが鍵に視線を落とす。」

この例では **Prompt Format = Timeline**、**Chunks = 2**、**Seconds per Chunk = 5** を選びます。初回の生成前に、次の2チャンク分をまとめて **Sequence Prompt** に貼り付けてください。

```text
[Chunk 1]
integrated_multimodal_description: [Shot 1] A static medium shot frames Mina on screen left and Ken on screen right across a small table. Mina (S1) sets a key on the table with her right hand. Looking at Ken, she says <d>[Japanese] ここに置くね</d>. The key rests between them.
overall_soundscape: A soft tap as the key touches the table, with quiet room tone underneath.
non_diegetic_music: N/A

[Chunk 2]
integrated_multimodal_description: [Shot 1] The same static shot continues. The key rests on the table between Mina on screen left and Ken on screen right. Ken lowers his gaze from Mina to the key. Mina watches him.
overall_soundscape: The quiet room tone continues.
non_diegetic_music: N/A
```

鍵を置く動作、鍵が触れる音、ミナのセリフはすべてChunk 1で完了します。Chunk 2は鍵がすでにテーブルの上にある状態から始め、ケンの視線を次の動きとして書きます。話者と話し方は `<d>…</d>` の外に、言語タグと実際のセリフは内側に書きます。

### 2. 秒数 — `Prompt Format = Timeline`

Samplerで設定した尺に合わせて、動画の先頭からの時間範囲を書きます。

**テンプレート**

```text
subject_definitions:
summary:
retention_analysis: [reference generation]
detailed_description:
overall_soundscape:
non_diegetic_music:

[0-5s]
Describe the first action here.

[5-10s]
Describe what happens next here.
```

**記入例**

```text
subject_definitions: The woman in the reference image.
retention_analysis: [reference generation] Keep her face and red coat.
overall_soundscape: Soft wind and flowing water.

[0-5s]
She walks to the railing and rests her hand on it.

[5-10s]
With her hand still on the railing, she turns to look at the river.
```

### 3. 区切り線で分ける — `Prompt Format = List`

`---` を単独の行に置きます。上から順に各チャンクへ渡るため、共通設定も各ブロックに書きます。

**テンプレート**

```text
subject_definitions:
summary:
retention_analysis: [reference generation]
detailed_description: Describe the first action here.
overall_soundscape:
non_diegetic_music:

---

subject_definitions:
summary:
retention_analysis: [reference generation]
detailed_description: Describe what happens next here.
overall_soundscape:
non_diegetic_music:
```

**記入例**

```text
subject_definitions: The woman in the reference image.
retention_analysis: [reference generation] Keep her face and red coat.
overall_soundscape: Soft wind and flowing water.

She walks to the railing and rests her hand on it.

---

subject_definitions: The woman in the reference image.
retention_analysis: [reference generation] Keep her face and red coat.
overall_soundscape: Soft wind and flowing water.

With her hand still on the railing, she turns to look at the river.
```

`Auto` でも形式を判別できます。まずは表記に対応する形式を明示すると確認しやすくなります。Chunk 1を先に確認したい場合は **Review Each Chunk** を選び、継続時も同じSequence Promptを使います。
