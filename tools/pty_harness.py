#!/usr/bin/env python3
"""Test harness for dropet: runs the binary under a real PTY, optionally emulates a Kitty
graphics terminal, captures the byte stream, sends keystrokes and reports timing/resources.

This is test tooling only; the widget itself is pure Blood. No third-party modules needed.
"""
import argparse, base64, errno, fcntl, json, os, pty, re, select, signal, struct, subprocess, sys, termios, time, zlib

def set_winsize(fd, cols, rows, xpix=0, ypix=0):
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', rows, cols, xpix, ypix))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bin', default=os.path.join(os.path.dirname(__file__), '..', 'dropet'))
    ap.add_argument('--mode', default='halfblock')
    ap.add_argument('--size', default='100x36')
    ap.add_argument('--pix', default='0x0')
    ap.add_argument('--seconds', type=float, default=2.0)
    ap.add_argument('--keys', default='')        # e.g. "1.0:q,0.5: " (seconds, key)
    ap.add_argument('--args', default='')        # extra args for dropet
    ap.add_argument('--capture', default='')     # write raw output bytes here
    ap.add_argument('--kitty-png-dir', default='')  # decode kitty PNG payloads into this dir
    ap.add_argument('--env', action='append', default=[])
    ap.add_argument('--report', default='')      # write JSON report here
    ap.add_argument('--timeline', default='')    # write [[seconds, output_offset], ...]
    ap.add_argument('--signal-at', default='')   # e.g. '1.0:TERM' sends SIGTERM instead of q
    ap.add_argument('--no-kitty-reply', action='store_true')  # emulate a terminal that inherits KITTY env but cannot do graphics
    a = ap.parse_args()
    cols, rows = [int(x) for x in a.size.split('x')]
    xpix, ypix = [int(x) for x in a.pix.split('x')]

    env = dict(os.environ)
    env.setdefault('TERM', 'xterm-256color')
    for kv in a.env:
        k, v = kv.split('=', 1)
        env[k] = v

    argv = [a.bin, '--mode', a.mode] + ([x for x in a.args.split(' ') if x])
    master, slave = pty.openpty()
    set_winsize(slave, cols, rows, xpix, ypix)
    t0 = time.monotonic()
    proc = subprocess.Popen(argv, stdin=slave, stdout=slave, stderr=slave, env=env, close_fds=True, preexec_fn=os.setsid)
    os.close(slave)

    # schedule keys: list of (t, bytes)
    sched = []
    for item in [x for x in a.keys.split(',') if x]:
        t, k = item.split(':', 1)
        k = k.replace('SPACE', ' ').replace('CTRLC', '\x03').replace('ESC', '\x1b')
        sched.append((float(t), k.encode()))
    sched.sort()

    out = bytearray()
    timeline = []
    kitty = (a.mode == 'kitty') or (env.get('KITTY_WINDOW_ID') or 'kitty' in env.get('TERM', '').lower() or 'ghostty' in env.get('TERM','').lower())
    replied = False
    pngs = []
    got_eof = False
    exit_code = None
    max_rss_kb = 0
    cpu_last = None
    proc_stat = None
    def read_proc_cpu(pid):
        try:
            st = open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()
            utime, stime = int(st[11]), int(st[12])
            rss_pages = int(st[21])
            return (utime + stime) / os.sysconf('SC_CLK_TCK'), rss_pages * os.sysconf('SC_PAGE_SIZE') // 1024
        except Exception:
            return None, 0
    quit_sent = False
    quit_at = None
    while True:
        now = time.monotonic() - t0
        rc = proc.poll()
        if rc is not None and exit_code is None:
            exit_code = rc
        # send scheduled keys
        while sched and now >= sched[0][0]:
            try:
                os.write(master, sched[0][1])
            except OSError:
                pass
            sched.pop(0)
        if now >= a.seconds and not sched and not quit_sent:
            try:
                if a.signal_at:
                    import signal as _sig
                    proc.send_signal(getattr(_sig, 'SIG' + a.signal_at.split(':')[1]))
                else:
                    os.write(master, b'q')
            except OSError:
                pass
            quit_sent = True
            quit_at = now
        if quit_sent and now - quit_at > 2.0 and proc.poll() is None:
            proc.kill()
        if exit_code is not None:
            # drain whatever is left and stop
            while True:
                r, _, _ = select.select([master], [], [], 0.05)
                if not r:
                    break
                try:
                    data = os.read(master, 65536)
                except OSError:
                    break
                if not data:
                    break
                out.extend(data)
            break
        r, _, _ = select.select([master], [], [], 0.02)
        if r:
            try:
                data = os.read(master, 65536)
            except OSError as e:
                if e.errno == errno.EIO:
                    data = b''
                else:
                    raise
            if data:
                out.extend(data)
                timeline.append([round(time.monotonic() - t0, 4), len(out)])
                # Emulate a Kitty graphics terminal: answer the support query with OK.
                if kitty and not replied and not a.no_kitty_reply and b'\x1b_Gi=31' in out:
                    os.write(master, b'\x1b_Gi=31;OK\x1b\\')
                    replied = True
        c, rss = read_proc_cpu(proc.pid)
        if c is not None:
            cpu_last = c
        if rss > max_rss_kb:
            max_rss_kb = rss
    # final
    try:
        rc = proc.wait(timeout=1.0)
        exit_code = rc
    except Exception:
        proc.kill()
        exit_code = proc.wait()
    c, rss = read_proc_cpu(proc.pid) if proc.poll() is None else (None, 0)
    elapsed = time.monotonic() - t0
    os.close(master)

    raw = bytes(out)
    text = raw.decode('utf-8', 'replace')

    # ---- analyse
    rep = {
        'argv': argv, 'size': a.size, 'seconds': elapsed, 'exit_code': exit_code,
        'bytes_out': len(raw), 'peak_rss_kb': max_rss_kb, 'cpu_seconds': cpu_last, 'cpu_pct_one_core': (100.0 * (cpu_last or 0) / elapsed),
        'entered_altscreen': '\x1b[?1049h' in text, 'left_altscreen': '\x1b[?1049l' in text,
        'hid_cursor': '\x1b[?25l' in text, 'showed_cursor': '\x1b[?25h' in text,
        'kitty_reply_sent': replied,
        'kitty_queries': len(re.findall(r'\x1b_Gi=31', text)),
        'kitty_deletes': text.count('\x1b_Ga=d,d=A'),
        'halfblock_frames_full': len(re.findall(r'\x1b\[1;1H', text)),
        'halfblock_glyphs': text.count('\u2580'),
        'truecolor_fg': len(re.findall(r'\x1b\[38;2;', text)),
        'truecolor_bg': len(re.findall(r'\x1b\[48;2;', text)),
    }
    # kitty PNG frames
    frames = re.findall(r'\x1b_Ga=T,f=100,i=1,p=1,q=1,C=1,c=(\d+),r=(\d+),s=(\d+),v=(\d+),m=(\d+);([A-Za-z0-9+/=]*)\x1b\\', text)
    rep['kitty_frames'] = len(frames)
    if frames:
        c, r, s, v, m, payload = frames[-1]
        rep['kitty_last'] = {'c': int(c), 'r': int(r), 's': int(s), 'v': int(v)}
        # decode chunked payloads: collect sequences between frames
        try:
            # extract all kitty graphics commands in order
            cmds = re.findall(r'\x1b_G([^;]*);([A-Za-z0-9+/=]*)\x1b\\', text)
            cur = bytearray(); frames_bytes = []
            for keys, data in cmds:
                if keys.startswith('a=T'):
                    cur = bytearray()
                    cur.extend(data.encode())
                    if 'm=0' in keys:
                        frames_bytes.append(bytes(cur))
                elif keys.startswith('m='):
                    cur.extend(data.encode())
                    if 'm=0' in keys:
                        frames_bytes.append(bytes(cur))
            if frames_bytes:
                last_png = base64.b64decode(frames_bytes[-1])
                rep['kitty_png_bytes'] = len(last_png)
                rep['kitty_png_ok'] = last_png[:8] == b'\x89PNG\r\n\x1a\n'
                if a.kitty_png_dir:
                    os.makedirs(a.kitty_png_dir, exist_ok=True)
                    open(os.path.join(a.kitty_png_dir, 'frame_last.png'), 'wb').write(last_png)
                    open(os.path.join(a.kitty_png_dir, 'frame_first.png'), 'wb').write(base64.b64decode(frames_bytes[0]))
                    rep['kitty_frames_decoded'] = len(frames_bytes)
        except Exception as e:
            rep['kitty_decode_error'] = str(e)
    # visible text extraction (strip CSI/OSC/kitty)
    plain = re.sub(r'\x1b_G[^\x1b]*\x1b\\', '', text)
    plain = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', plain)
    rep['visible_chars'] = len(plain)
    rep['has_loading'] = 'LOADING' in text or 'WAITING' in text
    if a.capture:
        open(a.capture, 'wb').write(raw)
    if a.report:
        open(a.report, 'w').write(json.dumps(rep, indent=1))
    if a.timeline:
        open(a.timeline, 'w').write(json.dumps(timeline))
    print(json.dumps(rep, indent=1))

if __name__ == '__main__':
    main()
