# pyopenjtalk TTS テスト

pyopenjtalk を用いた日本語テキスト音声合成のテストスクリプト。
中間処理（G2P、形態素解析、アクセント、フルコンテキストラベル）の出力と、各処理ステップの時間計測を行う。

## 必要環境

- Python 3.9+
- [uv](https://docs.astral.sh/uv/)

依存パッケージ（uv が自動インストール）:
- pyopenjtalk
- numpy
- scipy

## 実行方法

```bash
uv run --with pyopenjtalk --with scipy --with numpy python synthesize.py
```

## ファイル構成

```
.
├── README.md
├── test_sentences.txt        # 入力テキスト（1行1文）
├── synthesize.py             # 合成スクリプト
└── output/
    ├── 01.wav ~ 10.wav       # 合成音声 (48kHz, 16bit)
    └── intermediate_output.txt  # 中間処理ログ
```

## 処理パイプライン

`synthesize.py` は pyopenjtalk の TTS パイプラインを分解し、各ステップの結果と処理時間を出力する。

```
テキスト
  │
  ├─ g2p(kana=False)    → 音素列     (例: "o h a y o o g o z a i m a s U")
  ├─ g2p(kana=True)     → カナ読み   (例: "オハヨーゴザイマス。")
  │
  ├─ run_frontend()     → NJD features (形態素解析 + アクセント情報)
  │   各ノード: 表層形, 読み, 品詞, アクセント核位置, モーラ数, 連結フラグ
  │
  ├─ make_label()       → フルコンテキスト HTS ラベル
  │   音素ごとの韻律コンテキスト (quinphone, アクセント句, 呼気段落 等)
  │
  └─ synthesize()       → 波形生成 (HTS エンジン)
      48kHz float64 → 16bit WAV として保存
```

## 計測結果例

| # | run_frontend | make_label | synthesize | total | audio | RTF |
|--:|---:|---:|---:|---:|---:|---:|
| 1 | 0.060ms | 0.165ms | 184.784ms | 185.010ms | 3.87s | 0.0478 |
| 2 | 0.132ms | 0.343ms | 220.640ms | 221.115ms | 4.45s | 0.0497 |
| 3 | 0.080ms | 0.206ms | 213.599ms | 213.885ms | 4.16s | 0.0514 |
| 4 | 0.133ms | 0.324ms | 230.077ms | 230.534ms | 4.55s | 0.0507 |
| 5 | 0.129ms | 0.328ms | 214.360ms | 214.816ms | 4.36s | 0.0493 |
| 6 | 0.095ms | 0.291ms | 274.492ms | 274.879ms | 5.33s | 0.0515 |
| 7 | 0.078ms | 0.191ms | 195.414ms | 195.683ms | 3.94s | 0.0496 |
| 8 | 1.013ms | 0.413ms | 258.487ms | 259.913ms | 4.96s | 0.0525 |
| 9 | 0.123ms | 0.336ms | 168.425ms | 168.884ms | 3.58s | 0.0472 |
| 10 | 0.058ms | 0.160ms | 158.765ms | 158.983ms | 3.35s | 0.0475 |
| **avg** | **0.190ms** | **0.276ms** | **211.904ms** | **212.370ms** | **4.25s** | **0.0499** |

- `run_frontend` + `make_label` は合計 ~0.5ms で、処理時間の 0.2% 以下
- `synthesize`（HTS 波形生成）が処理時間の 99.8% 以上を占める
- RTF（Real-Time Factor）は平均 0.05 = 実時間の約 20 倍速
