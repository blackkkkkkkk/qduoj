/*
 * OJ 共享顶部导航条
 * 供 SPA 之外的静态页面（/anim/ 算法动画、/static/classtool/ 教师工具）使用，
 * 让这些页面与主站保持同一套导航，避免用户进入后无法回到 OJ。
 *
 * 用法：在 <body> 开头引入
 *   <script src="/static/oj-nav/nav.js"></script>
 * 脚本会自行插入样式与导航条 DOM，无需额外 CSS。
 */
(function () {
  if (window.__ojNavReady) return
  window.__ojNavReady = true

  // 与 NavBar.vue 中的 CLASSTOOL_VERSION 保持一致
  var CLASSTOOL_URL = '/static/classtool/index.html?v=20261203'
  // 算法动画的 HTML 早期被浏览器按 7 天缓存存过，改版后不换 URL 就看不到新页面
  var ANIM_URL = '/anim/animations/?v=20261203b'

  var SVG_ATTR = 'viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" ' +
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'

  var ICONS = {
    home: '<path d="M2.4 7.5 8 3l5.6 4.5V13a1 1 0 0 1-1 1h-3v-3.6h-3.2V14h-3a1 1 0 0 1-1-1z"/>',
    keypad: '<g><rect x="2" y="2" width="3.5" height="3.5" rx=".7"/><rect x="6.25" y="2" width="3.5" height="3.5" rx=".7"/>' +
      '<rect x="10.5" y="2" width="3.5" height="3.5" rx=".7"/><rect x="2" y="6.25" width="3.5" height="3.5" rx=".7"/>' +
      '<rect x="6.25" y="6.25" width="3.5" height="3.5" rx=".7"/><rect x="10.5" y="6.25" width="3.5" height="3.5" rx=".7"/>' +
      '<rect x="2" y="10.5" width="3.5" height="3.5" rx=".7"/><rect x="6.25" y="10.5" width="3.5" height="3.5" rx=".7"/>' +
      '<rect x="10.5" y="10.5" width="3.5" height="3.5" rx=".7"/></g>',
    trophy: '<path d="M5 2.4h6v3.1a3 3 0 0 1-6 0z"/><path d="M5 3.6H3.1v.9a2 2 0 0 0 2 2"/>' +
      '<path d="M11 3.6h1.9v.9a2 2 0 0 1-2 2"/><path d="M8 8.6v2.4"/><path d="M5.4 13.4h5.2"/>',
    people: '<circle cx="5.9" cy="5.9" r="2.2"/><path d="M2.4 13c0-1.9 1.6-3.2 3.5-3.2s3.5 1.3 3.5 3.2"/>' +
      '<circle cx="11.4" cy="6.5" r="1.6"/><path d="M10.6 9.8c1.5.2 2.6 1.3 2.6 3"/>',
    listbox: '<rect x="2" y="3" width="12" height="10" rx="1"/><path d="M4.6 6h6.8M4.6 8h6.8M4.6 10h4.4"/>',
    pulse: '<path d="M1.4 8h2.7l1.7-4.2 2.4 8.4 1.7-4.2h4.7"/>',
    podium: '<rect x="1.8" y="8.4" width="3.4" height="5.2" rx=".6"/><rect x="6.3" y="4.2" width="3.4" height="9.4" rx=".6"/>' +
      '<rect x="10.8" y="9.8" width="3.4" height="3.8" rx=".6"/>',
    film: '<rect x="2" y="3" width="12" height="10" rx="1"/><path d="M6 3v10M10.2 3v10"/>' +
      '<path d="M2 6.4h4M2 9.6h4M10.2 6.4h3.8M10.2 9.6h3.8"/>',
    briefcase: '<rect x="2" y="5" width="12" height="8.2" rx="1"/><path d="M6 5V3.6a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1V5"/>' +
      '<path d="M2 8.6h12"/>',
    info: '<circle cx="8" cy="8" r="6"/><path d="M8 7.3v3.9"/><path d="M8 4.9h.01"/>',
    caret: '<path d="M3.2 5.4 6 8.4l2.8-3"/>'
  }

  var ITEMS = [
    { key: 'home', label: '首页', href: '/', icon: 'home' },
    { key: 'problem', label: '问题', href: '/problem', icon: 'keypad' },
    { key: 'contest', label: '比赛', href: '/contest', icon: 'trophy' },
    { key: 'class', label: '班级', href: '/class', icon: 'people' },
    { key: 'exercise', label: '题单中心', href: '/exercise-center', icon: 'listbox' },
    { key: 'status', label: '状态', href: '/status', icon: 'pulse' },
    {
      key: 'rank', label: '排名', icon: 'podium', children: [
        { label: 'ACM 排名', href: '/acm-rank' },
        { label: 'OI 排名', href: '/oi-rank' }
      ]
    },
    { key: 'anim', label: '算法动画', href: ANIM_URL, icon: 'film' },
    { key: 'tool', label: '教师工具', href: CLASSTOOL_URL, icon: 'briefcase' },
    {
      key: 'about', label: '关于', icon: 'info', children: [
        { label: '评测机', href: '/about' },
        { label: '常见问题', href: '/FAQ' }
      ]
    }
  ]

  var CSS = [
    '#oj-nav{position:sticky;top:0;z-index:1000;display:flex;align-items:stretch;height:60px;',
    'background:#fff;box-shadow:0 1px 5px 0 rgba(0,0,0,.1);',
    'font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",Arial,sans-serif;',
    'font-size:14px;line-height:normal;text-align:left;box-sizing:border-box}',
    '#oj-nav *{box-sizing:border-box}',
    '#oj-nav .oj-brand{display:flex;align-items:center;flex:none;margin:0 22px 0 14px;',
    'font-size:20px;font-weight:600;color:#515a6e;text-decoration:none;white-space:nowrap}',
    '#oj-nav .oj-brand:hover{color:#2d8cf0}',
    '#oj-nav .oj-menu{display:flex;align-items:stretch;flex:1 1 auto;min-width:0;margin:0;padding:0;list-style:none}',
    '#oj-nav .oj-item{position:relative;display:flex;align-items:center;flex:none;gap:6px;padding:0 16px;',
    'border-bottom:2px solid transparent;color:#515a6e;font-size:14px;text-decoration:none;white-space:nowrap;',
    'cursor:pointer;-webkit-user-select:none;user-select:none}',
    '#oj-nav .oj-item>a{display:flex;align-items:center;gap:6px;height:100%;color:inherit;text-decoration:none}',
    '#oj-nav .oj-item:hover,#oj-nav .oj-item.open{color:#2d8cf0}',
    '#oj-nav .oj-item.active{color:#2d8cf0;border-bottom-color:#2d8cf0}',
    '#oj-nav .oj-item svg{width:16px;height:16px;flex:none}',
    '#oj-nav .oj-caret{width:10px;height:10px;margin-left:-2px;transition:transform .2s}',
    '#oj-nav .oj-item.open .oj-caret,#oj-nav .oj-right.open .oj-caret{transform:rotate(180deg)}',
    '#oj-nav .oj-right{display:flex;align-items:center;flex:none;margin-left:auto;position:relative}',
    '#oj-nav .oj-user{display:flex;align-items:center;gap:5px;height:60px;padding:0 10px;',
    'color:#515a6e;font-size:16px;cursor:pointer}',
    '#oj-nav .oj-user:hover,#oj-nav .oj-right.open .oj-user{color:#2d8cf0}',
    '#oj-nav .oj-btn{display:inline-block;margin-left:8px;padding:4px 14px;border:1px solid #dcdee2;',
    'border-radius:16px;color:#515a6e;font-size:14px;text-decoration:none}',
    '#oj-nav .oj-btn:hover{color:#2d8cf0;border-color:#2d8cf0}',
    '#oj-nav .oj-dropdown{display:none;position:absolute;top:100%;left:0;min-width:132px;padding:6px 0;',
    'background:#fff;border-radius:4px;box-shadow:0 2px 8px rgba(0,0,0,.16);z-index:20}',
    '#oj-nav .oj-right .oj-dropdown{left:auto;right:0}',
    '#oj-nav .oj-item.open>.oj-dropdown,#oj-nav .oj-right.open .oj-dropdown{display:block}',
    '#oj-nav .oj-dropdown a{display:block;padding:8px 16px;color:#515a6e;font-size:14px;text-decoration:none;white-space:nowrap}',
    '#oj-nav .oj-dropdown a:hover{background:#f3f3f3;color:#2d8cf0}',
    '#oj-nav .oj-sep{height:1px;margin:5px 0;background:#e8eaec}',
    '@media (max-width:1180px){#oj-nav .oj-item{padding:0 10px}#oj-nav .oj-brand{margin-right:10px;font-size:18px}}',
    '@media (max-width:980px){#oj-nav .oj-menu{overflow-x:auto;scrollbar-width:none}',
    '#oj-nav .oj-menu::-webkit-scrollbar{display:none}#oj-nav .oj-brand{display:none}}'
  ].join('')

  function icon(name, cls) {
    return '<svg ' + SVG_ATTR + (cls ? ' class="' + cls + '"' : '') + '>' + ICONS[name] + '</svg>'
  }

  function currentKey() {
    var p = location.pathname
    if (/^\/anim\//.test(p)) return 'anim'
    if (/^\/static\/classtool\//.test(p)) return 'tool'
    if (p === '/' || p === '/index.html') return 'home'
    if (/^\/problem/.test(p)) return 'problem'
    if (/^\/contest/.test(p)) return 'contest'
    if (/^\/class/.test(p)) return 'class'
    if (/^\/exercise/.test(p)) return 'exercise'
    if (/^\/status/.test(p)) return 'status'
    if (/rank/.test(p)) return 'rank'
    if (/^\/(about|FAQ)/.test(p)) return 'about'
    return ''
  }

  var active = currentKey()
  var html = '<a class="oj-brand" href="/">信息学oj</a><ul class="oj-menu">'

  ITEMS.forEach(function (it) {
    var cls = 'oj-item' + (it.key === active ? ' active' : '')
    if (it.children) {
      var sub = it.children.map(function (c) {
        return '<a href="' + c.href + '">' + c.label + '</a>'
      }).join('')
      html += '<li class="' + cls + '" data-drop>' + icon(it.icon) + it.label +
        icon('caret', 'oj-caret') + '<div class="oj-dropdown">' + sub + '</div></li>'
    } else {
      html += '<li class="' + cls + '"><a href="' + it.href + '">' + icon(it.icon) + it.label + '</a></li>'
    }
  })

  html += '</ul><div class="oj-right"></div>'

  var nav = document.createElement('header')
  nav.id = 'oj-nav'
  nav.innerHTML = html

  var style = document.createElement('style')
  style.id = 'oj-nav-style'
  style.appendChild(document.createTextNode(CSS))

  function mount() {
    if (!document.getElementById('oj-nav-style')) {
      document.head.appendChild(style)
    }
    if (!document.getElementById('oj-nav')) {
      document.body.insertBefore(nav, document.body.firstChild)
    }
    // 下拉菜单：点击展开，点空白处收起
    nav.addEventListener('click', function (e) {
      var holder = e.target.closest('[data-drop], .oj-right')
      var opened = nav.querySelectorAll('.open')
      for (var i = 0; i < opened.length; i++) {
        if (opened[i] !== holder) opened[i].classList.remove('open')
      }
      if (holder && holder.querySelector('.oj-dropdown') && !e.target.closest('.oj-dropdown')) {
        holder.classList.toggle('open')
      }
    })
    document.addEventListener('click', function (e) {
      if (nav.contains(e.target)) return
      var opened = nav.querySelectorAll('.open')
      for (var i = 0; i < opened.length; i++) opened[i].classList.remove('open')
    })
    loadUser()
  }

  function loadUser() {
    var right = nav.querySelector('.oj-right')
    if (!right || !window.fetch) return
    fetch('/api/profile', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json() })
      .then(function (res) {
        var d = res && res.data
        if (d && d.user && d.user.username) {
          var isAdmin = d.user.admin_type === 'admin' || d.user.admin_type === 'super_admin'
          var items = [
            '<a href="/user-home">我的主页</a>',
            '<a href="/status?myself=1">我的提交</a>',
            '<a href="/setting/profile">设置</a>'
          ]
          if (isAdmin) items.push('<a href="/admin">管理</a>')
          items.push('<div class="oj-sep"></div><a href="#" data-logout>退出</a>')
          right.innerHTML = '<div class="oj-user">' + escapeHtml(d.user.username) +
            icon('caret', 'oj-caret') + '<div class="oj-dropdown">' + items.join('') + '</div></div>'
          var out = right.querySelector('[data-logout]')
          if (out) {
            out.addEventListener('click', function (e) {
              e.preventDefault()
              fetch('/api/logout', { credentials: 'same-origin' }).then(function () {
                location.href = '/'
              }, function () { location.href = '/' })
            })
          }
        } else {
          right.innerHTML = '<a class="oj-btn" href="/">登录</a><a class="oj-btn" href="/">注册</a>'
        }
      })
      .catch(function () {
        right.innerHTML = '<a class="oj-btn" href="/">登录</a>'
      })
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
    })
  }

  if (document.body) mount()
  else document.addEventListener('DOMContentLoaded', mount)
})()
