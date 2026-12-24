const { chromium } = require('playwright-core'), { WebSocketServer } = require('ws'), fs = require('fs'), http = require('http');
const { spawn, execFileSync, spawnSync } = require('child_process');
const click = (x, y) => spawnSync('python', ['-c', `import ctypes as c,time;u=c.windll.user32;u.SetCursorPos(${x},${y});time.sleep(.2);u.mouse_event(2,0,0,0,0);u.mouse_event(4,0,0,0,0)`]);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
fs.mkdirSync('out', { recursive: true });
http.createServer((q, r) => { r.setHeader('content-type', q.url === '/page.js' ? 'text/javascript' : 'text/html; charset=utf-8');
  r.end(q.url === '/page.js' ? fs.readFileSync('page.js') : '<body style="background:#123;color:#fff;font:40px sans-serif">deneme <canvas id=c width=600 height=300></canvas><script>let k=0;setInterval(()=>{const x=c.getContext("2d");x.fillStyle="hsl("+(k+=5)+",70%,50%)";x.fillRect(k%600,k%300,80,80)},33)</script><script src=/page.js></script>'); }).listen(8756);
let name = '', file = null, bytes = 0, mimes = [];
new WebSocketServer({ port: 8755 }).on('connection', (s) => { let got = 0; s.on('message', (d, bin) => {
  if (!bin) { const m = JSON.parse(d); mimes.push(m.mime); file = fs.openSync(`out/${name}-${mimes.length}.mp4`, 'w'); return; }
  got += d.length; bytes += d.length; fs.writeSync(file, d); s.send(JSON.stringify({ type: 'ack', bytes: got })); }); });
const shot = (n) => spawnSync('powershell', ['-c', `Add-Type -A System.Windows.Forms,System.Drawing;$b=[Windows.Forms.SystemInformation]::VirtualScreen;$i=New-Object Drawing.Bitmap $b.Width,$b.Height;[Drawing.Graphics]::FromImage($i).CopyFromScreen($b.Location,[Drawing.Point]::Empty,$b.Size);$i.Save("$pwd\\out\\${n}.png")`]);
async function open(auto) {
  const p = spawn('python', ['app.py'], { stdio: 'inherit', env: { ...process.env, WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: '--remote-debugging-port=9333' + (auto ? ' --auto-select-desktop-capture-source="Entire screen"' : '') } });
  for (let i = 0; i < 40; i++) { await wait(500); try { const b = await chromium.connectOverCDP('http://127.0.0.1:9333'); const g = b.contexts()[0].pages()[0]; await g.waitForFunction(() => window.canShare); return { p, b, g }; } catch (e) { if (i === 39) throw e; } }
}
const run = async (g, q, sound, sec) => { name = q + (sound ? '-ses' : ''); bytes = 0; mimes = []; 
  const cdp = await g.context().newCDPSession(g);
  const pending = cdp.send('Runtime.evaluate', { expression: `go('${q}',${sound}).then(JSON.stringify,e=>'HATA '+e.name+': '+e.message)`, awaitPromise: true, userGesture: true });
  await wait(2500); click(578, 126); await wait(1200); shot(name + '-1'); click(290, 224); await wait(700); if (sound) click(674, 448); await wait(700); shot(name + '-2'); click(633, 537);
  const r = await pending; await wait(sec * 1000);
  console.log(name, r.result.value, '| mime', mimes, '| kbit', Math.round(bytes * 8 / sec / 1000), '|', JSON.stringify(await g.evaluate(() => [window.info, window.log]))); 
  await g.evaluate(() => window.sender?.stop()); await wait(500); };
(async () => {
  let code = 0; const tone = spawn('python', ['tone.py']);
  try {
    let { p, b, g } = await open(true);
    console.log(await g.evaluate(() => navigator.userAgent + ' canShare=' + canShare()));
    for (const [q, s] of [['normal', false], ['normal', true], ['high', true]]) await Promise.race([run(g, q, s, 8), wait(40000).then(() => console.log(q, s, 'ZAMAN ASIMI'))]);
    shot('calisirken'); execFileSync('taskkill', ['/pid', String(p.pid), '/t', '/f']); await wait(2500);
  } catch (e) { console.log(e); code = 1; shot('hata'); }
  tone.kill(); process.exit(code);
})();
