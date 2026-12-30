"""Reusable non-musical event clicks and existing-narration mixing."""
from pathlib import Path
import subprocess
import wave
import numpy as np


def write_effects(events, duration, output, rate=44100):
    sound = np.zeros(int((duration+1)*rate),dtype=np.float32)
    rng = np.random.default_rng(42)
    for time in sorted(set(e['time'] for e in events)):
        if not 0 <= time <= duration:
            raise ValueError('Event time outside video')
        length = int(rate*.055)
        click = rng.standard_normal(length)*np.exp(-np.linspace(0,9,length))*.12
        start = int(time*rate)
        sound[start:start+length] += click
    with wave.open(str(output),'wb') as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(rate)
        wav.writeframes((np.clip(sound,-1,1)*32767).astype('<i2').tobytes())


def mix_narration(video, narration, output, effects_volume=.25):
    from .export import ffmpeg_path
    video, narration, output = map(Path,(video,narration,output))
    for path in (video,narration):
        if not path.is_file():
            raise ValueError(f'Input file does not exist: {path}')
    if output.resolve() in (video.resolve(),narration.resolve()):
        raise ValueError('Output must differ from inputs')
    if not 0 <= effects_volume <= 1:
        raise ValueError('Effects volume must be between zero and one')
    output.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run([ffmpeg_path(),'-v','error','-y','-i',str(video),'-i',str(narration),
        '-filter_complex',f'[0:a]volume={effects_volume}[fx];[1:a]apad[voice];[fx][voice]amix=inputs=2:duration=first:normalize=0[a]',
        '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-movflags','+faststart',str(output)],check=True)
