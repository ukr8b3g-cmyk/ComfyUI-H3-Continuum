## H3 Continuum 4.0.1 — Run Storage path reliability

This patch addresses a reported Windows safetensors serialization error (`os error 3`). New temporary filenames are shorter (118 → 37 characters), and the actual selected storage directory is checked with a tiny CPU write, atomic rename and reopen before sampling. Errors now identify the storage path. Existing Runs, Takes, savepoints and workflow formats remain intact.

Windows CPU full regression rerun: 2,059 passed, 477 skipped, 0 failed. The earlier 209 related regressions also passed, including long-path and interruption tests. The reporter's exact environment and GPU generation have not been retested. Restart ComfyUI and refresh the browser with Ctrl+F5 after updating. Do not delete existing Runs or Takes.

[Details and limitations](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.1/docs/RELEASE_NOTES_V401.md) · [日本語README](https://github.com/ukr8b3g-cmyk/ComfyUI-H3-Continuum/blob/v4.0.1/README_JA.md)

### 日本語

保存時のパス関連エラー対策です。一時ファイル名の短縮、生成前の保存先検査、具体的なパスを示すエラー表示を追加しました。既存のRun・Takeを維持し、Windows CPUの関連回帰209件は合格しています。報告者の環境・GPU生成は未確認です。
