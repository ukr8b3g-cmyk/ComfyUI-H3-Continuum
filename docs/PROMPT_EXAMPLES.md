# Write one action per chunk

[V4 quick start](../README.md) · [日本語](PROMPT_EXAMPLES_JA.md)

## Quick Start — A different prompt for each chunk

Write all chunk instructions in **Sequence Prompt** before the first run. The examples use **Chunks = 2** and **Seconds per Chunk = 5**. Choose one of the three formats.

The REF2VA templates are based on a format shared by **hatt2**. Fill in the fields you need.

### 1. Chunk numbers — `Prompt Format = Timeline`

Put each header on its own line. Text above the first header is shared across chunks.

**Template**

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

**Example**

```text
subject_definitions: The woman in the reference image.
retention_analysis: [reference generation] Keep her face and red coat.
overall_soundscape: Soft wind and flowing water.

[Chunk 1]
She walks to the railing and rests her hand on it.

[Chunk 2]
With her hand still on the railing, she turns to look at the river.
```

#### From one sentence to two chunks

**Your idea:** “Mina, on the left, sets a key on the table with her right hand and tells Ken, on the right, ‘ここに置くね’. Ken then looks down at the key.”

Set **Prompt Format = Timeline**, **Chunks = 2**, and **Seconds per Chunk = 5** for this example. Before the first run, paste both chunks into **Sequence Prompt**.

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

The key lands once in Chunk 1. Its tap and Mina’s line belong there. Chunk 2 opens with the key already on the table and gives Ken the next action. Keep the speaker and delivery outside `<d>…</d>`. Put the language tag and the exact spoken words inside.

### 2. Time ranges — `Prompt Format = Timeline`

Use time ranges measured from the start of the video and aligned with the chunk duration set in the Sampler.

**Template**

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

**Example**

```text
subject_definitions: The woman in the reference image.
retention_analysis: [reference generation] Keep her face and red coat.
overall_soundscape: Soft wind and flowing water.

[0-5s]
She walks to the railing and rests her hand on it.

[5-10s]
With her hand still on the railing, she turns to look at the river.
```

### 3. Separate prompt blocks — `Prompt Format = List`

Put `---` on its own line. The blocks go to chunks in order, so repeat shared details in each block.

**Template**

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

**Example**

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

`Auto` can detect these formats. Select the matching format explicitly if you are trying them for the first time. To review Chunk 1 before generating Chunk 2, use **Review Each Chunk** and keep the same Sequence Prompt when continuing.
