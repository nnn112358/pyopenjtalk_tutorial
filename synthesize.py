import time
import pyopenjtalk
import numpy as np
from scipy.io import wavfile
from pathlib import Path

output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

with open("test_sentences.txt", "r", encoding="utf-8") as f:
    sentences = [line.strip() for line in f if line.strip()]

lines = []

def out(s=""):
    print(s)
    lines.append(s)

all_times = []

for i, text in enumerate(sentences, 1):
    out(f"{'='*70}")
    out(f"[{i:02d}] {text}")
    out(f"{'='*70}")

    # 1) G2P (display only, separate from pipeline timing)
    t0 = time.perf_counter()
    phonemes = pyopenjtalk.g2p(text, kana=False, join=True)
    t_g2p_phone = time.perf_counter() - t0

    t0 = time.perf_counter()
    kana = pyopenjtalk.g2p(text, kana=True)
    t_g2p_kana = time.perf_counter() - t0

    out(f"  G2P (phoneme): {phonemes}")
    out(f"  G2P (kana)   : {kana}")
    out(f"  [time] g2p(phoneme): {t_g2p_phone*1000:.3f}ms  g2p(kana): {t_g2p_kana*1000:.3f}ms")

    # 2) run_frontend: NJD features (morpheme / accent info)
    t0 = time.perf_counter()
    njd_features = pyopenjtalk.run_frontend(text)
    t_frontend = time.perf_counter() - t0

    out(f"  NJD features ({len(njd_features)} nodes):")
    for j, feat in enumerate(njd_features):
        out(f"    [{j}] {feat['string']}  read={feat['pron']}  "
            f"pos={feat['pos']}  acc={feat['acc']}  "
            f"mora_size={feat['mora_size']}  chain={feat['chain_flag']}")
    out(f"  [time] run_frontend: {t_frontend*1000:.3f}ms")

    # 3) make_label: full-context HTS labels
    t0 = time.perf_counter()
    labels = pyopenjtalk.make_label(njd_features)
    t_label = time.perf_counter() - t0

    out(f"  Full-context labels ({len(labels)}):")
    for lab in labels:
        out(f"    {lab}")
    out(f"  [time] make_label: {t_label*1000:.3f}ms")

    # 4) synthesize: HTS engine waveform generation from labels
    t0 = time.perf_counter()
    x, sr = pyopenjtalk.synthesize(labels)
    t_synth = time.perf_counter() - t0

    out_path = output_dir / f"{i:02d}.wav"
    wavfile.write(str(out_path), sr, x.astype(np.int16))
    duration = len(x) / sr

    t_total = t_frontend + t_label + t_synth
    out(f"  [time] synthesize: {t_synth*1000:.3f}ms")
    out(f"  [time] total (frontend+label+synth): {t_total*1000:.3f}ms")
    out(f"  Audio: {duration:.2f}s  RTF: {t_total/duration:.4f} -> {out_path}")
    out()

    all_times.append({
        "text": text,
        "g2p_phone": t_g2p_phone,
        "g2p_kana": t_g2p_kana,
        "frontend": t_frontend,
        "label": t_label,
        "synth": t_synth,
        "total": t_total,
        "audio_dur": duration,
    })

# Summary table
out(f"{'='*70}")
out("Summary")
out(f"{'='*70}")
out(f"{'#':>3}  {'frontend':>10}  {'make_label':>10}  {'synthesize':>10}  "
    f"{'total':>10}  {'audio':>7}  {'RTF':>8}")
for idx, t in enumerate(all_times, 1):
    out(f"{idx:3d}  {t['frontend']*1000:>9.3f}ms  {t['label']*1000:>9.3f}ms  "
        f"{t['synth']*1000:>9.3f}ms  {t['total']*1000:>9.3f}ms  "
        f"{t['audio_dur']:>6.2f}s  {t['total']/t['audio_dur']:>8.4f}")

avg = lambda key: sum(t[key] for t in all_times) / len(all_times)
tot = lambda key: sum(t[key] for t in all_times)
out(f"{'avg':>3}  {avg('frontend')*1000:>9.3f}ms  {avg('label')*1000:>9.3f}ms  "
    f"{avg('synth')*1000:>9.3f}ms  {avg('total')*1000:>9.3f}ms  "
    f"{avg('audio_dur'):>6.2f}s  {tot('total')/tot('audio_dur'):>8.4f}")

report_path = output_dir / "intermediate_output.txt"
with open(report_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"\nSaved to {report_path}")
