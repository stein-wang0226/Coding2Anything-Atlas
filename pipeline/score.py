import wave
import numpy as np


def note(t, midi, decay):
    phase = 2*np.pi*440*2**((midi-69)/12)*t
    tone = np.sin(phase) + .22*np.sin(2.001*phase) + .08*np.sin(3*phase)
    return tone * np.minimum(1, t*90) * np.exp(-decay*t)


def compose(path, cfg):
    rate = 48000
    t = np.arange(round(rate*cfg['seconds']))/rate
    audio = np.zeros((len(t),2))
    for i in range(24):
        start = round(i*len(t)/24)
        u = t[:len(t)-start]
        pitch = [62,69,76,78,81,76,69,73,78,85,81,76][i%12]
        chime = note(u,pitch,3.2)*(.12 if i%3 else .23)
        audio[start:] += chime[:,None] * np.array([1,.65])[::(-1)**i]
        if i%6 == 0:
            audio[start:] += .22*note(u,[38,35,31,38][i//6],.85)[:,None]
    audio *= np.clip((cfg['seconds']-t)*1.8,0,1)[:,None]
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,rate,0,'NONE','NONE'))
        f.writeframes((audio*28000).clip(-32767,32767).astype('<i2').tobytes())
