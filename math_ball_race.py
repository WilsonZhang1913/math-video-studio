"""Compatibility entry point for the original ball-race command."""
import argparse
import json
from pathlib import Path
from math_video.core.pipeline import render as render_topic
from math_video.core.export import VideoSettings
from math_video.core.timeline import Timeline
from math_video.topics.ball_race.simulation import value, simulate, logheight
from math_video.topics.ball_race.topic import BallRace

ROOT = Path(__file__).resolve().parent


def timeline(cfg):
    return list(Timeline.counts(cfg['max_n'],cfg['seconds_per_count'],cfg['checkpoints'],cfg['checkpoint_hold']).knots)


def render(cfg, output, width=1280, fps=30):
    return render_topic(BallRace(),cfg,output,VideoSettings(width,fps))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--config',type=Path,default=ROOT/'race.json')
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/demo.mp4')
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--fps',type=int,default=30)
    args = parser.parse_args()
    render(json.loads(args.config.read_text()),args.output,args.width,args.fps)
