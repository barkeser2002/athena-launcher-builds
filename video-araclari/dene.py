#!/usr/bin/env python3
"""Yeni ffmpeg'i oyundaki komutlarla dener: her örnekten doğru sayıda, boş olmayan kare ve ses gelmeli."""
import functools, http.server, os, re, subprocess, sys, threading

ffmpeg, klasor = os.path.abspath(sys.argv[1]), sys.argv[2]
G, Y, KARE = 320, 180, 90


class Sessiz(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *_):
        pass

    def do_GET(self):
        """Oynatma listesi, Twitch'teki gibi uzunluğu bildirilmeden gelir: 9.1 bunu kopma sanıp sonsuza kadar yeniden isteyebiliyor."""
        if not self.path.endswith('.m3u8'):
            return super().do_GET()
        with open(os.path.join(self.directory, os.path.basename(self.path)), 'rb') as dosya:
            liste = dosya.read()
        self.send_response(200)
        self.send_header('Content-Type', 'application/vnd.apple.mpegurl')
        self.send_header('Transfer-Encoding', 'chunked')
        self.end_headers()
        self.wfile.write(b'%x\r\n' % len(liste) + liste + b'\r\n0\r\n\r\n')


sunucu = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Sessiz, directory=klasor))
sunucu.handle_error = lambda *_: None  # ffmpeg işi bitince bağlantıyı kapatır
threading.Thread(target=sunucu.serve_forever, daemon=True).start()
hata = 0
for ad in sorted(os.listdir(klasor)):
    if ad.endswith('.ts'):
        continue
    adres = f'http://127.0.0.1:{sunucu.server_port}/{ad}'
    # Aynı seçenekler: Mappet VideoDecoder.command ve LinkOpener.probe
    izin = ['-protocol_whitelist', 'http,https,httpproxy,tls,tcp,crypto,data,rtmp,rtmps,rtmpt']
    bilgi = subprocess.run([ffmpeg, '-nostdin', '-hide_banner', *izin, '-i', adres], capture_output=True, timeout=120).stderr.decode()
    bas = [ffmpeg, '-nostdin', '-hide_banner', '-loglevel', 'warning', *izin, '-rw_timeout', '15000000',
           '-reconnect', '1', '-reconnect_delay_max', '4', '-user_agent', 'Mappet', '-headers', 'X-Deneme: 1\r\n', '-ss', '1.000', '-i', adres]
    v = subprocess.run([*bas, '-map', '0:v:0', '-vf', f'fps=30.000:start_time=0,scale={G}:{Y}:force_original_aspect_ratio=decrease:flags=bilinear,pad={G}:{Y}:-1:-1,setsar=1',
                        '-pix_fmt', 'bgra', '-f', 'rawvideo', 'pipe:1'], capture_output=True, timeout=120)
    s = subprocess.run([*bas, '-map', '0:a:0', '-af', 'aresample=48000:async=1:first_pts=0', '-ac', '2', '-ar', '48000', '-c:a', 'pcm_s16le', '-f', 's16le', 'pipe:1'], capture_output=True, timeout=120)
    kare = len(v.stdout) / (G * Y * 4)
    sure = len(s.stdout) / (48000 * 4)
    iyi = abs(kare - KARE) <= 3 and len(set(v.stdout[:200000])) > 20 and abs(sure - 3) < 0.3 and re.search(r'Duration: 00:00:0[34]\.\d\d', bilgi) and ' fps' in bilgi and 'Audio: ' in bilgi and any(s.stdout[100000:200000])
    print('tamam' if iyi else 'BOZUK', ad, f'{kare:.0f} kare, {sure:.2f} sn ses', v.stderr.decode()[:300], s.stderr.decode()[:300])
    hata |= not iyi

# https: bu dosya video değil, ama ffmpeg'in bunu (ya da sunucunun yanıt kodunu) söyleyebilmesi için şifreli bağlantının kurulması gerekir
h = subprocess.run([ffmpeg, '-nostdin', '-hide_banner', '-i', 'https://raw.githubusercontent.com/barkeser2002/athena-launcher-builds/main/README.md'], capture_output=True, timeout=60).stderr.decode()
baglandi = 'Invalid data found' in h or 'Server returned' in h
print('tamam' if baglandi else 'BOZUK', 'https', h[-300:])
hata |= not baglandi
sys.exit(hata)
