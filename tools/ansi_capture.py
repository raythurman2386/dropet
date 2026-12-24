#!/usr/bin/env python3
"""Renders a raw dropet half-block capture (from pty_harness.py) into a PNG terminal screenshot.
Usage: ansi_capture.py CAPTURE COLS ROWS OUT.png [--timeline TL.json --at SECONDS] [--cell 10x20]
Test tooling only; parses just the escape sequences dropet's fallback renderer emits."""
import argparse, json, re, struct, sys, zlib

def write_png(path, w, h, rgb):
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0); raw.extend(rgb[y*stride:(y+1)*stride])
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)

def render(raw, cols, rows, cw, ch):
    # cell grid: fg, bg, glyph
    fg = [[(0,0,0)]*cols for _ in range(rows)]
    bg = [[(11,7,16)]*cols for _ in range(rows)]
    glyph = [[' ']*cols for _ in range(rows)]
    cr = cc = 0
    wrapped = False
    cur_fg = (255,255,255); cur_bg = (0,0,0)
    text = raw.decode('utf-8', 'replace')
    i = 0; n = len(text)
    while i < n:
        ch_ = text[i]
        if ch_ == '\x1b':
            if i + 1 < n and text[i+1] == '[':
                m = re.match(r'\x1b\[([0-9;?]*)([A-Za-z])', text[i:])
                if not m:
                    i += 1; continue
                params, final = m.group(1), m.group(2)
                i += m.end()
                if final == 'H':
                    parts = params.split(';') if params else ['1','1']
                    if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
                        cr = max(0, int(parts[0]) - 1); cc = max(0, int(parts[1]) - 1)
                    elif params in ('',):
                        cr = cc = 0
                        wrapped = False
                elif final == 'J' and params in ('2', ''):
                    for y in range(rows):
                        for x in range(cols):
                            fg[y][x] = (255,255,255); bg[y][x] = (5,7,14); glyph[y][x] = ' '
                elif final == 'm':
                    parts = params.split(';')
                    j = 0
                    while j < len(parts):
                        if parts[j] == '38' and j + 4 < len(parts) and parts[j+1] == '2':
                            cur_fg = (int(parts[j+2]), int(parts[j+3]), int(parts[j+4])); j += 5; continue
                        if parts[j] == '48' and j + 4 < len(parts) and parts[j+1] == '2':
                            cur_bg = (int(parts[j+2]), int(parts[j+3]), int(parts[j+4])); j += 5; continue
                        j += 1
                continue
            elif i + 2 < n and text[i+1] == '_':
                # kitty graphics: skip to ST
                j = text.find('\x1b\\', i)
                i = j + 2 if j >= 0 else n
                continue
            else:
                i += 1; continue
        elif ch_ == '\u2580':
            if 0 <= cr < rows and 0 <= cc < cols:
                fg[cr][cc] = cur_fg; bg[cr][cc] = cur_bg; glyph[cr][cc] = '\u2580'
            cc += 1
            if cc >= cols:
                cc = 0; cr += 1; wrapped = True
            else:
                wrapped = False
        elif ch_ == '\r':
            cc = 0
        elif ch_ == '\n':
            if not wrapped:
                cr += 1
            wrapped = False
            cc = 0
        i += 1
    w, h = cols * cw, rows * ch
    rgb = bytearray(w * h * 3)
    for y in range(rows):
        for x in range(cols):
            top = fg[y][x] if glyph[y][x] == '\u2580' else bg[y][x]
            bot = bg[y][x]
            for py in range(ch):
                col = top if py < ch // 2 else bot
                base = ((y * ch + py) * w + x * cw) * 3
                for px in range(cw):
                    rgb[base + px*3: base + px*3 + 3] = bytes(col)
    return w, h, bytes(rgb)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('capture'); ap.add_argument('cols', type=int); ap.add_argument('rows', type=int); ap.add_argument('out')
    ap.add_argument('--timeline', default=''); ap.add_argument('--at', type=float, default=-1)
    ap.add_argument('--cell', default='10x18')
    a = ap.parse_args()
    raw = open(a.capture, 'rb').read()
    if a.timeline and a.at >= 0:
        tl = json.load(open(a.timeline))
        off = 0
        for t, o in tl:
            if t <= a.at + 0.02: off = o
        raw = raw[:off]
    cw, ch = [int(x) for x in a.cell.split('x')]
    w, h, rgb = render(raw, a.cols, a.rows, cw, ch)
    write_png(a.out, w, h, rgb)
    digest = zlib.crc32(rgb) & 0xffffffff
    print(json.dumps({'out': a.out, 'width': w, 'height': h, 'crc': digest}))

if __name__ == '__main__':
    main()
