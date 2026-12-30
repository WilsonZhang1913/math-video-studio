import argparse
import json
from pathlib import Path
from .core.export import VideoSettings
from .core.pipeline import render
from .topics.registry import TOPICS

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = {'ball-race':ROOT/'race.json','pythagoras':ROOT/'configs/pythagoras.json','overflow-race':ROOT/'configs/overflow-race.json','combinations':ROOT/'configs/combinations.json'}


def main():
    parser = argparse.ArgumentParser(description='Render a math topic using the shared video pipeline')
    parser.add_argument('--topic',choices=TOPICS,default='ball-race')
    parser.add_argument('--config',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--fps',type=int,default=30)
    parser.add_argument('--narration',type=Path,help='Existing WAV, timed to this episode')
    args = parser.parse_args()
    config = json.loads((args.config or DEFAULTS[args.topic]).read_text())
    output = args.output or ROOT/'outputs'/f'{args.topic}.mp4'
    try:
        result = render(TOPICS[args.topic](),config,output,VideoSettings(args.width,args.fps),args.narration)
    except ValueError as error:
        parser.error(str(error))
    print(f'Created {result}')


if __name__ == '__main__':
    main()
