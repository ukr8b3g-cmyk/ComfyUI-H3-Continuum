# 4.0.1 — Run Storage path reliability

[English quick start](../README.md) · [日本語README](../README_JA.md) · [Model files and wiring](V4_WORKFLOWS.md) · [4.0.0 results and limitations](RELEASE_NOTES_V400.md)

A Windows user reported a safetensors serialization error (`os error 3`) when saving V4 chunks. This patch addresses the storage path and improves diagnostics; the reporter's exact environment has not yet been reproduced.

- New raw filenames use 61 characters instead of 80 for a standard revision; temporary raw filenames use 37 instead of 118. Existing recorded filenames, Run identity, schema and accepted Takes remain unchanged.
- Before sampling, the selected storage directory is checked with a tiny CPU safetensors write, same-directory atomic rename and reopen. If storage fails, the error includes the attempted path and its length. Previously published Takes and savepoints are protected even on preflight, rename or reopen failure.
- The current Standard graph is text-only; Pika and Accelerator share one WebP. No changes to the shipped workflow assets, sampling implementation, models or required dependencies.

## Validation

Windows CPU full regression rerun: 2,059 passed, 477 skipped, 0 failed (CUDA disabled, standalone test environment). Earlier targeted run: 209 related regression cases passed, including transaction crash recovery, Review, named savepoints, legacy raw filenames and simulated long-path/failed-write cases. No new GPU sampling run. The reporter's machine has not been tested. GitHub Release only; Registry submission remains on hold.

## 日本語

Windows環境で報告された保存時の `os error 3` に対し、保存ファイル名の短縮、生成前の実際の書き込み・リネーム・再読み込み確認、保存先を明示するエラー表示を追加しました。既存のRun・Take・Savepointは変更しません。Windows CPUの関連回帰209件が合格しましたが、報告者の環境およびGPU生成は未確認です。

更新後はComfyUIを再起動し、ブラウザーをCtrl+F5で再読み込みしてください。まだエラーが出る場合は、新しいRunで短いRun Nameを指定して試し、保存先パスを含むログをお知らせください。既存Takeは削除しないでください。
