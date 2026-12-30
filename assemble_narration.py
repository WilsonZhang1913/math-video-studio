"""Join the supplied narration sections; no speech generator is called."""
import argparse,subprocess
from pathlib import Path
from math_video.core.narration import assemble
from math_video.core.export import ffmpeg_path

ROOT=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',type=Path,default=ROOT/'assets/narration/combinations-v4/manifest.json')
    p.add_argument('--output',type=Path,default=ROOT/'outputs/combinations-v4-narration.wav')
    args=p.parse_args()
    assemble(args.manifest,args.output)
    subprocess.run([ffmpeg_path(),'-v','error','-y','-i',str(args.output),'-c:a','libmp3lame','-q:a','2',str(args.output.with_suffix('.mp3'))],check=True)
    print(f'Created {args.output}')

if __name__=='__main__':main()
