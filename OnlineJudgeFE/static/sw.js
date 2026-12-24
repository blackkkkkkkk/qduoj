/* Service Worker：静态资源缓存 + 导航请求网络优先
 * 目标是二次访问提速；不缓存 /api/，避免登录态数据串号。
 */
const VERSION = 'oj-v1.3.0'
const STATIC_CACHE = `${VERSION}-static`
const RUNTIME_CACHE = `${VERSION}-runtime`

self.addEventListener('install', (event) => {
  event.waitUntil(
    self.skipWaiting()
  )
})

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys
          .filter((key) => key !== STATIC_CACHE && key !== RUNTIME_CACHE)
          .map((key) => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  )
})

self.addEventListener('fetch', (event) => {
  const request = event.request
  if (request.method !== 'GET') return

  const url = new URL(request.url)
  if (url.origin !== self.location.origin) return

  // 接口一律走网络，绝不缓存（含登录态、实时判题状态）
  if (url.pathname.startsWith('/api/')) return

  // 导航请求：网络优先，失败回落缓存首页
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request, {cache: 'no-store'})
        .then((response) => {
          const copy = response.clone()
          caches.open(RUNTIME_CACHE).then((cache) => cache.put(request, copy)).catch(() => undefined)
          return response
        })
        .catch(() => caches.match(request).then((cached) => cached || caches.match('/')))
    )
    return
  }

  // 课堂工具箱 / 共享导航的静态页面：文件名不带 hash，必须网络优先，保证刷新立刻拿到新版
  if (/^\/static\/(classtool|oj-nav)\//.test(url.pathname)) {
    event.respondWith(
      fetch(request, {cache: 'no-store'})
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone()
            caches.open(RUNTIME_CACHE).then((cache) => cache.put(request, copy)).catch(() => undefined)
          }
          return response
        })
        .catch(() => caches.match(request))
    )
    return
  }

  // 静态资源与上传图片：先给缓存，同时后台更新
  if (/^\/(static|public)\//.test(url.pathname)) {
    event.respondWith(
      caches.open(RUNTIME_CACHE).then(async (cache) => {
        const cached = await cache.match(request)
        const network = fetch(request)
          .then((response) => {
            if (response && response.ok) cache.put(request, response.clone()).catch(() => undefined)
            return response
          })
          .catch(() => cached)
        return cached || network
      })
    )
  }
})
