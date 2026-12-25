#!/usr/bin/env python3
"""Mappet'in kullandığı video araçlarının listesini kurar.

Yeni bir sürüm listeye ancak şu şartlarla girer:
  yt-dlp   projenin GPG imzası doğru, dosyalar en az 24 saattir değişmemiş, program açılıyor
  quickjs  imzası yok: dosyalar en az 7 gündür değişmemiş, program açılıyor
  ffmpeg   kendi derlememiz (video-araclari.yml, kaynağın GPG imzasıyla ve oynatma denemesiyle)
Bir şey tutmazsa hata verip çıkar, oyunculardaki liste olduğu gibi kalır.
"""
import datetime, hashlib, json, os, re, subprocess, sys, tempfile, urllib.request

BURASI = os.path.dirname(os.path.abspath(__file__))
KENDI = os.environ.get('GITHUB_REPOSITORY', 'barkeser2002/athena-launcher-builds')
IMZACI = 'AC0CBBE6848D6A873464AF4E57CF65933B5A7581'
SIMDI = datetime.datetime.now(datetime.timezone.utc)


def al(url):
    istek = urllib.request.Request(url, headers={'User-Agent': 'video-araclari'})
    if url.startswith('https://api.github.com/') and os.environ.get('GH_TOKEN'):
        istek.add_header('Authorization', 'Bearer ' + os.environ['GH_TOKEN'])
    with urllib.request.urlopen(istek, timeout=120) as yanit:
        return yanit.read()


def surumler(repo):
    return [s for s in json.loads(al(f'https://api.github.com/repos/{repo}/releases?per_page=30')) if not s['draft']]


def zaman(yazi):
    return datetime.datetime.fromisoformat(yazi.replace('Z', '+00:00'))


def bekledi(surum, saat):
    """Sonradan değiştirilen bir dosya da bekleme süresini baştan başlatır."""
    son = max([zaman(surum['published_at'])] + [zaman(d['updated_at']) for d in surum['assets']])
    return SIMDI - son >= datetime.timedelta(hours=saat)


def sayi(surum):
    return [int(p) for p in re.findall(r'\d+', surum)]


def engelliler():
    satirlar = open(os.path.join(BURASI, 'engelli.txt'), encoding='utf-8').read().splitlines()
    return {tuple(s.split()) for s in satirlar if s.strip() and not s.startswith('#')}


def sec(arac, repo, saat):
    uygun = [s for s in surumler(repo) if not s['prerelease'] and bekledi(s, saat) and (arac, s['tag_name']) not in engelliler()]
    if not uygun:
        sys.exit(f'{arac}: uygun sürüm yok')
    return max(uygun, key=lambda s: sayi(s['tag_name']))


def indir(repo, etiket, ad, ozet):
    url = f'https://github.com/{repo}/releases/download/{etiket}/{ad}'
    veri = al(url)
    if hashlib.sha256(veri).hexdigest() != ozet:
        sys.exit(f'{ad}: özet tutmuyor')
    return url, veri


def calistir(veri, *secenekler):
    with tempfile.TemporaryDirectory() as k:
        yol = os.path.join(k, 'arac')
        with open(yol, 'wb') as d:
            d.write(veri)
        os.chmod(yol, 0o755)
        return subprocess.run([yol, *secenekler], capture_output=True, text=True, timeout=120, check=True).stdout.strip()


def ytdlp():
    repo = 'yt-dlp/yt-dlp'
    etiket = sec('yt-dlp', repo, 24)['tag_name']
    with tempfile.TemporaryDirectory() as k:
        for ad in ('SHA2-256SUMS', 'SHA2-256SUMS.sig'):
            with open(os.path.join(k, ad), 'wb') as d:
                d.write(al(f'https://github.com/{repo}/releases/download/{etiket}/{ad}'))
        imza(os.path.join(BURASI, 'yt-dlp.asc'), IMZACI, os.path.join(k, 'SHA2-256SUMS.sig'), os.path.join(k, 'SHA2-256SUMS'))
        ozetler = {p[1]: p[0] for p in (s.split() for s in open(os.path.join(k, 'SHA2-256SUMS'))) if len(p) == 2}
    for ad in ('yt-dlp.exe', 'yt-dlp_macos', 'yt-dlp_linux'):
        url, veri = indir(repo, etiket, ad, ozetler[ad])
        # Eski bir sürümün imzalı dosyaları yeni etiketle gelemesin
        if ad == 'yt-dlp_linux' and sayi(calistir(veri, '--version')) != sayi(etiket):
            sys.exit('yt-dlp: sürüm etiketle aynı değil')
        yield ad, ozetler[ad], url


def imza(anahtar, parmak_izi, imza_dosyasi, dosya):
    with tempfile.TemporaryDirectory() as ev:
        gpg = ['gpg', '--homedir', ev, '--batch', '--quiet']
        subprocess.run([*gpg, '--import', anahtar], check=True)
        cikti = subprocess.run([*gpg, '--status-fd', '1', '--verify', imza_dosyasi, dosya], capture_output=True, text=True)
        gecerli = [s.split() for s in cikti.stdout.splitlines() if s.startswith('[GNUPG:] VALIDSIG ')]
        if cikti.returncode != 0 or not any(s[-1] == parmak_izi for s in gecerli):
            sys.exit(f'{os.path.basename(dosya)}: imza doğrulanamadı\n{cikti.stderr}')


def quickjs():
    repo = 'quickjs-ng/quickjs'
    surum = sec('quickjs', repo, 7 * 24)
    ozetler = {d['name']: (d.get('digest') or '').replace('sha256:', '') for d in surum['assets']}
    for ad in ('qjs-windows-x86_64.exe', 'qjs-darwin', 'qjs-linux-x86_64'):
        if ad not in ozetler:
            print(f'quickjs {surum["tag_name"]}: {ad} yok, atlandı')
            continue
        url, veri = indir(repo, surum['tag_name'], ad, ozetler[ad])
        if ad == 'qjs-linux-x86_64' and calistir(veri, '-e', 'print(6 * 7)') != '42':
            sys.exit('quickjs: deneme tutmadı')
        yield ad, ozetler[ad], url


def ffmpeg():
    uygun = [s for s in surumler(KENDI) if re.fullmatch(r'video-tools-\d[\d.]*-\d+', s['tag_name']) and ('ffmpeg', s['tag_name'][12:]) not in engelliler()]
    surum = max(uygun, key=lambda s: sayi(s['tag_name']))
    ozetler = {d['name']: (d.get('digest') or '').replace('sha256:', '') for d in surum['assets']}
    for ad in ('ffmpeg-windows-x64.exe', 'ffmpeg-macos', 'ffmpeg-linux-x64'):
        url, _ = indir(KENDI, surum['tag_name'], ad, ozetler[ad])
        yield ad, ozetler[ad], url


if __name__ == '__main__':
    if sys.argv[1:2] == ['imza']:
        imza(*sys.argv[2:6])
        sys.exit()
    satirlar = [f'{ad}={ozet} {url}' for arac in (ffmpeg, ytdlp, quickjs) for ad, ozet, url in arac()]
    with open(sys.argv[1], 'w', newline='\n') as d:
        d.write('\n'.join(['date=' + SIMDI.strftime('%Y-%m-%dT%H:%M'), *satirlar]) + '\n')
    print(open(sys.argv[1]).read())
