
import io
import torch
from voxcpm import VoxCPM
from voxcpm.model.voxcpm import LoRAConfig
from huggingface_hub import snapshot_download
from pydub import AudioSegment
import numpy as np
import soundfile as sf

# Setup LoRA
lora_repo = "ErnarBahat/VoxCPM-KazakhTTS-Lora"
lora_path = snapshot_download(repo_id=lora_repo)

lora_cfg = LoRAConfig(
    enable_lm=True, enable_dit=True, r=32, alpha=16,
    target_modules_lm=["q_proj", "v_proj", "k_proj", "o_proj"],
    target_modules_dit=["q_proj", "v_proj", "k_proj", "o_proj"],
)

print("Loading model once...")
model = VoxCPM.from_pretrained(
    "openbmb/VoxCPM1.5", 
    lora_config=lora_cfg,
    lora_weights_path=lora_path
)
model.set_lora_enabled(True)

def get_eng_to_kaz_tts(input_wav_path, text_in_english, text_in_kazakh):
    print(f"Generating Kazakh speech: {text_in_kazakh[:100]}...")
    
    with torch.no_grad():
        # Using fewer timesteps (12) significantly lowers peak VRAM usage
        wav = model.generate(
            text=text_in_kazakh,
            prompt_wav_path=input_wav_path,
            prompt_text=text_in_english,
            cfg_value=2.0,
            inference_timesteps=15 
        )

        if hasattr(wav, 'detach'):
            # If it's a Tensor, move it to CPU and convert
            wav_cpu = wav.detach().cpu().numpy()
        else:
            # It's already a Numpy array (common in some VoxCPM versions)
            wav_cpu = wav

    # Convert to PCM16
    wav_norm = np.clip(wav_cpu, -1.0, 1.0)
    wav_int = (wav_norm * 32767).astype(np.int16)
    
    byte_io = io.BytesIO()
    sf.write(byte_io, wav_int, model.tts_model.sample_rate, format='WAV')
    byte_io.seek(0)
    
    audio_segment = AudioSegment.from_wav(byte_io)
    
    # Final cleanup of local arrays
    del wav_norm, wav_int, wav_cpu
    return audio_segment