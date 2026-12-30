"""Topic-agnostic orchestration: prepare, schedule, draw, encode, optionally narrate."""
import json
import math
from pathlib import Path
import tempfile
from .audio import write_effects, mix_narration
from .canvas import Canvas
from .export import VideoSettings, encode_frames
from .topic import Topic


def render(topic: Topic, config: dict, output, settings=None, narration=None):
    settings = settings or VideoSettings()
    prepared = topic.prepare(config)
    output = Path(output)
    if narration and output.resolve() == Path(narration).resolve():
        raise ValueError('Output must differ from narration input')
    if narration and not Path(narration).is_file():
        raise ValueError(f'Narration does not exist: {narration}')
    output.parent.mkdir(parents=True,exist_ok=True)
    count = math.ceil(prepared.timeline.duration*settings.fps)

    def frames():
        for index in range(count):
            seconds = index/settings.fps
            canvas = Canvas(settings.width,settings.height)
            prepared.draw(canvas,prepared.timeline.progress_at(seconds),seconds)
            if index == count-1:
                canvas.image.save(output.with_suffix('.png'))
            yield canvas.image

    with tempfile.TemporaryDirectory() as temp:
        effects = Path(temp)/'effects.wav'
        write_effects(prepared.events,prepared.timeline.duration,effects)
        base = Path(temp)/'base.mp4' if narration else output
        encode_frames(frames(),settings,effects,base)
        if narration:
            mix_narration(base,narration,output)
    output.with_suffix('.json').write_text(json.dumps(prepared.report,indent=2))
    return output
