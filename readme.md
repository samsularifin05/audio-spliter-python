# Audio Splitter Python

Aplikasi pemisahan audio menggunakan Demucs untuk memisahkan vokal, drum, bass, dan instrumen lainnya.

## Instalasi

1. Clone repository:
```bash
git clone https://github.com/samsularifin05/audio-spliter-python.git
cd audio-spliter-python
```

2. Buat dan aktifkan virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# atau
.venv\Scripts\activate     # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Penggunaan

```bash
python separate.py <file_audio> [mode_kualitas]
```

### Mode Kualitas:
- `fast` - Model htdemucs, proses cepat
- `good` - Model htdemucs_ft, kualitas baik (default)
- `best` - Model htdemucs_ft dengan multiple shifts, kualitas tertinggi (lambat)

### Contoh:
```bash
# Kualitas terbaik (recommended)
python separate.py audio1.mp3 best

# Kualitas baik (default)
python separate.py audio1.mp3 good

# Proses cepat
python separate.py audio1.mp3 fast
```

## Output

File hasil pemisahan akan disimpan di folder `out/` dengan format:
- `vocals.wav` - Vokal
- `drums.wav` - Drum
- `bass.wav` - Bass
- `other.wav` - Instrumen lainnya

## Format Audio yang Didukung

- MP3
- WAV
- FLAC
- M4A
- Dan format audio lainnya yang didukung oleh librosa/torchaudio

## Sistem Requirements

- Python 3.8+
- RAM minimal 4GB (8GB recommended)
- GPU CUDA optional (untuk proses lebih cepat)

## Lisensi

MIT License