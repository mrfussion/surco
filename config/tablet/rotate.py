#!/usr/bin/python3
import os, signal, struct, time
from pathlib import Path

def orientation(x, y, z):
    if abs(z) > 425 or max(abs(x),abs(y)) < 270 or abs(abs(x)-abs(y)) < 105:
        return None
    if abs(x) > abs(y):
        return 0 if x > 0 else 2
    return 1 if y > 0 else 3

def main():
    base = Path('/run/phj-rotate')
    axes = next(p.parent for p in Path('/sys/bus/iio/devices').glob('iio:device*/name')
                if p.read_text().strip() == 'kxtf9')
    event = next(p.name for p in Path('/sys/class/input').glob('event*')
                 if (p/'device/name').read_text().strip() == 'gpio-keys')
    fd = os.open('/dev/input/'+event, os.O_NONBLOCK|os.O_RDONLY)
    locked = False
    angle = int(Path('/sys/class/graphics/fbcon/rotate').read_text())
    pending, count, prev, last = None, 0, None, -1
    def toggle(*_):
        nonlocal locked, pending, count
        locked = not locked
        pending, count = None, 0
    signal.signal(signal.SIGUSR1, toggle)
    while True:
        try:
            for _,_,kind,key,val in struct.iter_unpack('@llHHi',os.read(fd, 16*32)):
                if (kind,key,val)==(1,153,1) and time.monotonic()-last > .4:
                    toggle()
                    last = time.monotonic()
        except BlockingIOError:
            pass
        if not locked:
            try:
                new = orientation(*(int((axes/f'in_accel_{a}_raw').read_text()) for a in 'xyz'))
            except OSError:
                new = None
            count = count+1 if new == pending else 1
            pending = new
            if count >= 3 and pending is not None:
                angle = pending
        vt = Path('/sys/class/tty/tty0/active').read_text().strip()
        state = (angle, locked, vt)
        if state != prev:
            if not prev or prev[0] != angle or prev[2] != vt:
                Path('/sys/class/graphics/fbcon/rotate_all').write_text(str(angle))
            tmp = base/'tmp'
            tmp.write_text(str(angle)+' '+('bloqueada' if locked else 'auto')+'\n')
            tmp.replace(base/'state')
            prev = state
        time.sleep(.25 if not locked else .4)
if __name__ == '__main__':
    main()
