"""Compatibility CLI for the reusable audio mixer."""
import argparse
from pathlib import Path
from math_video.core.audio import mix_narration

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video',type=Path,default=ROOT/'outputs/demo.mp4')
    parser.add_argument('--narration',type=Path,default=ROOT/'outputs/narration.wav')
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/demo-narrated.mp4')
    args = parser.parse_args()
    try:
        mix_narration(args.video,args.narration,args.output)
    except ValueError as error:
        parser.error(str(error))
    print(f'Created {args.output}')


if __name__ == '__main__':
    main()
