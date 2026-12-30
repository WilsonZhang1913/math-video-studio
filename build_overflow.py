"""Render all 20 formula layers, optionally adding the supplied Sound narration."""
import argparse
import json
from pathlib import Path
from math_video.core.export import VideoSettings
from math_video.core.pipeline import render
from math_video.core.audio import mix_narration
from math_video.topics.overflow_race.topic import OverflowRace

ROOT=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mix-only',action='store_true')
    p.add_argument('--silent',action='store_true',help='Effects only; omit voiceover')
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--fps',type=int,default=30)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    base=ROOT/'outputs/overflow-race.mp4'
    narration=ROOT/'outputs/overflow-narration.wav'
    output=args.output or (base if args.silent else ROOT/'outputs/overflow-race-narrated.mp4')
    if args.mix_only:
        if args.silent: p.error('--mix-only requires narration')
        mix_narration(base,narration,output)
    else:
        cfg=json.loads((ROOT/'configs/overflow-race.json').read_text())
        render(OverflowRace(),cfg,output,VideoSettings(args.width,args.fps),None if args.silent else narration)
    print(f'Created {output}')


if __name__=='__main__': main()
