"""Streaming frame encoding shared by every topic."""
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


def ffmpeg_path():
    path = shutil.which('ffmpeg')
    if path:
        return path
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


@dataclass(frozen=True)
class VideoSettings:
    width: int = 1280
    fps: int = 30

    @property
    def height(self):
        return round(self.width*9/16)

    def __post_init__(self):
        if self.width < 320 or self.width % 2 or self.height % 2 or self.fps <= 0:
            raise ValueError('Use positive fps and an even 16:9 size, such as width 1280 or 1920')


def encode_frames(frames, settings, audio, output):
    output = Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    command = [ffmpeg_path(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{settings.width}x{settings.height}','-r',str(settings.fps),'-i','-',
        '-i',str(audio),'-c:v','libx264','-preset','fast','-crf','20',
        '-pix_fmt','yuv420p','-c:a','aac','-shortest','-movflags','+faststart',str(output)]
    proc = subprocess.Popen(command,stdin=subprocess.PIPE)
    try:
        for frame in frames:
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg export failed')
    except BaseException:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        if not proc.stdin.closed:
            proc.stdin.close()
        raise
