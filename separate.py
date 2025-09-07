import sys, os, subprocess, tempfile, shutil
from demucs.pretrained import get_model
from demucs.apply import apply_model
import torch
import torchaudio
import librosa
import soundfile as sf


def separate(input_path, out_dir="out", model_name="htdemucs_ft", shifts=1):
    """
    Separate audio with improved quality settings

    Args:
        input_path: Path to input audio file
        out_dir: Output directory
        model_name: Model to use (htdemucs_ft for best quality)
        shifts: Number of random shifts for better quality (1-5)
    """
    os.makedirs(out_dir, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # Use the fine-tuned model for better quality
    model = get_model(model_name)
    model.to(device)
    model.eval()

    # Load audio with higher quality settings
    try:
        waveform, sample_rate = torchaudio.load(input_path)
    except:
        # Use librosa with higher quality settings for MP3 files
        audio_data, sample_rate = librosa.load(input_path, sr=44100, mono=False)
        if audio_data.ndim == 1:
            audio_data = audio_data[None, :]  # Add channel dimension
        waveform = torch.from_numpy(audio_data).float()

    # Ensure proper sample rate (44.1kHz for best quality)
    target_sr = 44100
    if sample_rate != target_sr:
        resampler = torchaudio.transforms.Resample(sample_rate, target_sr)
        waveform = resampler(waveform)
        sample_rate = target_sr

    # Resample to model's expected sample rate if different
    if sample_rate != model.samplerate:
        resampler = torchaudio.transforms.Resample(sample_rate, model.samplerate)
        waveform = resampler(waveform)

    # Convert to the right number of channels
    if waveform.shape[0] != model.audio_channels:
        if waveform.shape[0] == 1 and model.audio_channels == 2:
            # Mono to stereo
            waveform = waveform.repeat(2, 1)
        elif waveform.shape[0] == 2 and model.audio_channels == 1:
            # Stereo to mono
            waveform = waveform.mean(dim=0, keepdim=True)

    mix = waveform.to(device)

    # Apply separation with improved settings
    with torch.no_grad():
        if shifts > 1:
            # Use multiple shifts for better quality (slower but higher quality)
            all_sources = []
            for shift in range(shifts):
                shifted_mix = (
                    torch.roll(mix, shifts=shift * 1000, dims=-1) if shift > 0 else mix
                )
                sources = apply_model(
                    model,
                    shifted_mix.unsqueeze(0),
                    overlap=0.5,  # Increased overlap for better quality
                    split=True,
                    progress=True,
                    device=device,
                )
                if shift > 0:
                    sources = torch.roll(sources, shifts=-shift * 1000, dims=-1)
                all_sources.append(sources)

            # Average all predictions
            sources = torch.stack(all_sources).mean(dim=0)
        else:
            sources = apply_model(
                model,
                mix.unsqueeze(0),
                overlap=0.5,  # Increased overlap for better quality
                split=True,
                progress=True,
                device=device,
            )
    stems = model.sources
    src_dir = os.path.join(
        out_dir, os.path.splitext(os.path.basename(input_path))[0] + f"_{model_name}"
    )
    os.makedirs(src_dir, exist_ok=True)

    # Save with high quality settings
    for i, name in enumerate(stems):
        wav_path = os.path.join(src_dir, f"{name}.wav")
        # Save as 32-bit float for maximum quality
        audio_data = sources[0, i].cpu()

        # Normalize to prevent clipping while preserving dynamics
        max_val = torch.abs(audio_data).max()
        if max_val > 0.95:
            audio_data = audio_data * (0.95 / max_val)

        # Save as high-quality WAV
        torchaudio.save(
            wav_path,
            audio_data,
            model.samplerate,
            encoding="PCM_F",  # 32-bit float
            bits_per_sample=32,
        )

    print(f"Audio separation completed! Files saved to: {src_dir}")
    print(f"Separated sources: {', '.join(stems)}")
    return src_dir


def separate_high_quality(input_path, out_dir="out"):
    """High quality separation with best settings"""
    return separate(
        input_path=input_path,
        out_dir=out_dir,
        model_name="htdemucs_ft",  # Fine-tuned model
        shifts=3,  # Multiple shifts for better quality
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python separate.py <audio_file> [quality_mode]")
        print("Quality modes:")
        print("  fast    - htdemucs model, quick processing")
        print("  good    - htdemucs_ft model, better quality")
        print("  best    - htdemucs_ft with multiple shifts, highest quality (slower)")
        sys.exit(1)

    inpath = sys.argv[1]
    quality_mode = sys.argv[2] if len(sys.argv) > 2 else "good"

    if quality_mode == "fast":
        result = separate(inpath, model_name="htdemucs", shifts=1)
    elif quality_mode == "good":
        result = separate(inpath, model_name="htdemucs_ft", shifts=1)
    elif quality_mode == "best":
        result = separate_high_quality(inpath)
    else:
        print(f"Unknown quality mode: {quality_mode}")
        print("Available modes: fast, good, best")
        sys.exit(1)

    print(f"Output directory: {result}")
