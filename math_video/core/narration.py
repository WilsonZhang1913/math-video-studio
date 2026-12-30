"""Assemble timed, separately generated voiceover sections with consistent levels."""
import json, subprocess
from pathlib import Path
from .export import ffmpeg_path


def assemble(manifest_path, output):
    manifest_path,output=Path(manifest_path),Path(output)
    sections=json.loads(manifest_path.read_text())
    if not sections:raise ValueError('At least one narration section is required')
    args=[ffmpeg_path(),'-v','error','-y']
    filters=[]
    for i,section in enumerate(sections):
        duration=float(section['duration'])
        if not 0<duration<=180:raise ValueError('Invalid section duration')
        rate=float(section.get('playback_rate',1))
        if not .5<=rate<=2:raise ValueError('Playback rate must be between 0.5 and 2')
        if section.get('silence'):
            args+=['-f','lavfi','-t',str(duration),'-i','anullsrc=r=48000:cl=mono']
        else:
            path=manifest_path.parent/section['file']
            if not path.is_file():raise ValueError(f'Missing narration part: {path}')
            if output.resolve()==path.resolve():raise ValueError('Output must differ from source clips')
            args+=['-i',str(path)]
        normalizer=',loudnorm=I=-18:TP=-2:LRA=11,aresample=48000' if section.get('normalize') and not section.get('silence') else ''
        filters.append(f'[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono,atempo={rate},apad=whole_dur={duration},atrim=duration={duration},asetpts=PTS-STARTPTS{normalizer}[a{i}]')
    filters.append(''.join(f'[a{i}]' for i in range(len(sections)))+f'concat=n={len(sections)}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11[out]')
    output.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(args+['-filter_complex',';'.join(filters),'-map','[out]','-ar','48000','-c:a','pcm_s16le',str(output)],check=True)
    return output
