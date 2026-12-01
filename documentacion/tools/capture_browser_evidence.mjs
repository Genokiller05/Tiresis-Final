import { spawn } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';

const edge = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const outputDir = path.resolve('documentacion/evidencias');
const profileDir = 'C:\\tmp\\tiresis_edge_evidence_final';
const port = 9334;
const baseUrl = 'https://tiresis-web-production.up.railway.app';

await mkdir(outputDir, { recursive: true });

const browser = spawn(edge, [
  '--headless=new',
  '--disable-gpu',
  '--hide-scrollbars',
  '--no-first-run',
  '--disable-default-apps',
  `--remote-debugging-port=${port}`,
  `--user-data-dir=${profileDir}`,
  '--window-size=1440,1000',
  `${baseUrl}/login`
], { windowsHide: true, stdio: 'ignore' });

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function getPage() {
  for (let attempt = 0; attempt < 30; attempt += 1) {
    try {
      const pages = await fetch(`http://127.0.0.1:${port}/json/list`).then((r) => r.json());
      const page = pages.find((item) => item.type === 'page');
      if (page) return page;
    } catch (_) {}
    await sleep(500);
  }
  throw new Error('No fue posible conectar con Edge DevTools.');
}

const page = await getPage();
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve, reject) => {
  ws.addEventListener('open', resolve, { once: true });
  ws.addEventListener('error', reject, { once: true });
});

let nextId = 1;
const pending = new Map();
ws.addEventListener('message', ({ data }) => {
  const message = JSON.parse(data);
  if (message.id && pending.has(message.id)) {
    const { resolve, reject } = pending.get(message.id);
    pending.delete(message.id);
    if (message.error) reject(new Error(JSON.stringify(message.error)));
    else resolve(message.result);
  }
});

function send(method, params = {}) {
  const id = nextId++;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
}

async function navigate(url, waitMs = 3500) {
  await send('Page.navigate', { url });
  await sleep(waitMs);
}

async function screenshot(name) {
  const result = await send('Page.captureScreenshot', {
    format: 'png',
    captureBeyondViewport: false,
    fromSurface: true
  });
  await writeFile(path.join(outputDir, name), Buffer.from(result.data, 'base64'));
}

try {
  await send('Page.enable');
  await send('Runtime.enable');
  await navigate(baseUrl, 3500);
  await send('Runtime.evaluate', {
    expression: `(() => {
      history.pushState({}, '', '/login');
      window.dispatchEvent(new PopStateEvent('popstate'));
      return true;
    })()`,
    returnByValue: true
  });
  await sleep(3500);
  await screenshot('E01_sitio_publico.png');

  await navigate(`${baseUrl}/api/ping`, 2000);
  await screenshot('E03_api_ping.png');

  await navigate('https://github.com/Genokiller05/Tiresis-Final', 5000);
  await screenshot('E04_repositorio_github.png');
} finally {
  ws.close();
  browser.kill();
}

console.log(`Evidencias guardadas en ${outputDir}`);
