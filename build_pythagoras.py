"""Build the narrated Pythagoras demo with the reusable video pipeline.

Uses the supplied Sound-generated WAV. Add --render to rebuild the animation.
"""
import argparse
import json
from pathlib import Path
from math_video.core.audio import mix_narration
from math_video.core.export import VideoSettings
from math_video.core.pipeline import render
from math_video.topics.pythagoras.topic import Pythagoras

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render',action='store_true',help='Render fresh animation before mixing')
    parser.add_argument('--narration',type=Path,default=ROOT/'outputs/pythagoras-narration.wav')
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/pythagoras-narrated.mp4')
    args = parser.parse_args()
    cfg = json.loads((ROOT/'configs/pythagoras.json').read_text())
    if args.render:
        render(Pythagoras(),cfg,args.output,VideoSettings(640,15),args.narration)
    else:
        mix_narration(ROOT/'outputs/pythagoras-demo.mp4',args.narration,args.output)
    print(f'Created {args.output}')


if __name__ == '__main__':
    main()
