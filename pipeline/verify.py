import json
import subprocess
import sys
from pathlib import Path


def check(config, movie, write=True):
    cmd = ['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-of', 'json', movie]
    streams = json.loads(subprocess.check_output(cmd))['streams']
    video, sound = streams
    expected = round(config['seconds'] * config['fps'])
    assert int(video['nb_read_frames']) == expected
    assert (video['width'], video['height']) == (config['width'], config['height'])
    assert video['r_frame_rate'] == f"{config['fps']}/1"
    assert video['codec_name'] == 'h264' and sound['codec_name'] == 'aac'
    for stream in streams:
        assert abs(float(stream['duration']) - config['seconds']) < .05
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-'],check=True)
    data = [{k:s.get(k) for k in ('codec_name','duration','width','height',
            'r_frame_rate','nb_read_frames','sample_rate')} for s in streams]
    if write:
        movie.with_suffix('.check.json').write_text(json.dumps(data, indent=2))
    print(data)


if __name__ == '__main__':
    check(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]))
