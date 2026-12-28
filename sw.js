// 更新任何檔案後，請把版本號 +1，舊快取才會清掉
const PREFIX = 'quiz152-';
const CACHE = PREFIX + 'v1';
const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-192.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-32.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(ASSETS.map(u => new Request(u, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  // 只刪自己的舊版快取（同網域的其他網站不受影響）
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

async function networkFirst(request) {
  const cache = await caches.open(CACHE);
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 3000);
  try {
    const res = await fetch(request, { signal: ctrl.signal });
    if (res.ok) {
      await cache.put('./index.html', res.clone());
      return res;
    }
    return (await cache.match('./index.html')) || res;
  } catch (e) {
    return (await cache.match('./index.html')) || Response.error();
  } finally {
    clearTimeout(timer);
  }
}

self.addEventListener('fetch', event => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== location.origin) return;

  // 本 App 首頁：有網路拿新版，離線或太慢就用快取
  const home = new URL('./', self.registration.scope).pathname;
  if (request.mode === 'navigate' && (url.pathname === home || url.pathname === home + 'index.html')) {
    event.respondWith(networkFirst(request));
    return;
  }
  // 其他資源：快取優先
  event.respondWith(
    caches.open(CACHE).then(c => c.match(request)).then(hit => hit || fetch(request))
  );
});
