#!/usr/bin/python3
"""Read the PHJ00 EC through the same SMBus word reads as Android."""
import ctypes as c
import fcntl
import subprocess
import time
from pathlib import Path

class Request(c.Structure):
    _fields_ = [('rw', c.c_ubyte), ('cmd', c.c_ubyte),
                ('size', c.c_uint), ('data', c.c_void_p)]

def sample():
    if 'i2c-1-mux (chan_id 1)' not in Path('/sys/bus/i2c/devices/i2c-5/name').read_text():
        raise ValueError('unexpected I2C bus')
    with open('/dev/i2c-5','rb',buffering=0) as f:
        fcntl.ioctl(f, 0x703, 0x58)
        def word(reg):
            data = c.create_string_buffer(36)
            fcntl.ioctl(f, 0x720, Request(1, reg, 3, c.addressof(data)))
            return int.from_bytes(data.raw[:2], 'little', signed=reg == 3)
        percent, current, full, design = map(word, (0, 3, 7, 8))
        if not 0 <= percent <= 100 or not 0 < full < 65535 or not 0 < design < 65535:
            raise ValueError('invalid EC data')
        if percent == 0:
            time.sleep(.5)
            if word(0) != 0:
                raise ValueError('unstable capacity')
        return percent, current, full, design

def publish(text):
    path = Path('/run/phj-battery/status')
    tmp = path.with_suffix('.tmp')
    tmp.write_text(text+'\n')
    tmp.replace(path)

if __name__ == '__main__':
    warned = 0
    while True:
        try:
            pct, current, full, design = sample()
            status = 'descargando' if current < 0 else 'cargando' if current > 0 else 'sin flujo neto'
            publish(f'Batería {pct}% · {status} · capacidad plena/diseño {full}/{design} ({full/design:.0%})')
            level = 2 if pct <= 7 else 1 if pct <= 15 else 0
            if current < 0 and level > warned:
                subprocess.run(['/usr/bin/wall', f'Batería baja: {pct}%'], check=False)
                warned = level
            if pct > 18 or current > 0:
                warned = 0
        except (OSError, ValueError) as e:
            publish('Batería sin lectura: '+str(e))
        time.sleep(30)
