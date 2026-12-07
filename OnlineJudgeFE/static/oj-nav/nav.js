/*
 * OJ 共享顶部导航条
 * 供 SPA 之外的静态页面（/anim/ 算法动画、/static/classtool/ 教师工具）使用，
 * 让这些页面与主站保持同一套导航，避免用户进入后无法回到 OJ。
 *
 * 用法：在 <body> 开头引入
 *   <script src="/static/oj-nav/nav.js"></script>
 * 脚本会自行插入样式与导航条 DOM，无需额外 CSS。
 *
 * 尺寸/字体/图标均对齐主站 NavBar.vue 里的 iView Menu 实测值（1440px 宽）：
 *   导航高 60px；品牌 margin 左右各 2%、20px/400；菜单项 padding 0 20px、14px；
 *   图标为 iView 同款 Ionicons 字体 14px（字体文件随本目录一起部署）；
 *   右侧按钮 12px、padding 6px 15px、高 32px、圆角 32px、间距 5px。
 */
(function () {
  if (window.__ojNavReady) return
  window.__ojNavReady = true

  // 与 NavBar.vue 中的 CLASSTOOL_VERSION 保持一致
  var CLASSTOOL_URL = '/static/classtool/index.html?v=20261203'
  // 算法动画的 HTML 早期被浏览器按 7 天缓存存过，改版后不换 URL 就看不到新页面
  var ANIM_URL = '/anim/animations/?v=20261203b'

  // 图标名 -> Ionicons 字符码。主站用 iView 的 <Icon>，这里直接用同一份字体文件，
  // 保证字形、字号、基线完全一致（自绘 SVG 做不到）。
  var ICONS = {
    home: '\uf144',
    keypad: '\uf450',
    trophy: '\uf356',
    people: '\uf47c',
    albums: '\uf3ca',
    paper: '\uf472',
    bookmarks: '\uf3ea',
    pulse: '\uf492',
    podium: '\uf344',
    film: '\uf42b',
    briefcase: '\uf3ee',
    info: '\uf149',
    caret: '\uf3d0'
  }

  var ITEMS = [
    { key: 'home', label: '首页', href: '/', icon: 'home' },
    { key: 'problem', label: '问题', href: '/problem', icon: 'keypad' },
    { key: 'contest', label: '比赛', href: '/contest', icon: 'trophy' },
    { key: 'exam', label: '试卷', href: '/exam', icon: 'paper' },
    { key: 'class', label: '班级', href: '/class', icon: 'people' },
    { key: 'exercise', label: '题单', href: '/exercise-center', icon: 'albums' },
    { key: 'article', label: '文章', href: '/article', icon: 'bookmarks' },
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

  var FONT = '"Helvetica Neue",Helvetica,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",Arial,sans-serif'

  var CSS = [
    // 与主站同一份 Ionicons 字体，图标才能和 iView 的 <Icon> 长得一样
    '@font-face{font-family:oj-icons;src:url("/static/oj-nav/ionicons.woff") format("woff");',
    'font-weight:400;font-style:normal;font-display:block}',

    // 容器：高度、字体、底色、投影均照主站 #header
    '#oj-nav{position:sticky;top:0;z-index:1000;display:flex;align-items:stretch;height:60px;',
    'background:#fff;box-shadow:0 1px 5px 0 rgba(0,0,0,.1);',
    'font-family:' + FONT + ';font-size:14px;line-height:normal;color:#515a6e;',
    '-webkit-font-smoothing:antialiased;text-align:left;box-sizing:border-box}',
    '#oj-nav *{box-sizing:border-box}',

    // 品牌名：主站 .logo 是 margin 左右 2%、20px、字重 400、行高 60px
    '#oj-nav .oj-brand{display:flex;align-items:center;flex:none;margin:0 2%;',
    'font-size:20px;font-weight:400;line-height:60px;color:#515a6e;text-decoration:none;white-space:nowrap}',
    '#oj-nav .oj-brand:hover{color:#2d8cf0}',

    // 菜单：主站 .ivu-menu-item 是 padding 0 20px、14px、行高 60px
    // 下划线用伪元素而不是 border：border 会把内容盒压成 58px，图标和文字会整体上移 1px
    '#oj-nav .oj-menu{display:flex;align-items:stretch;flex:1 1 auto;min-width:0;margin:0;padding:0;list-style:none}',
    '#oj-nav .oj-item{position:relative;display:flex;align-items:center;flex:none;padding:0 20px;',
    'color:#515a6e;font-size:14px;line-height:60px;text-decoration:none;',
    'white-space:nowrap;cursor:pointer;-webkit-user-select:none;user-select:none}',
    '#oj-nav .oj-item:after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:transparent}',
    '#oj-nav .oj-item>a{display:flex;align-items:center;height:100%;color:inherit;text-decoration:none}',
    '#oj-nav .oj-item:hover,#oj-nav .oj-item.open{color:#2d8cf0}',
    '#oj-nav .oj-item.active{color:#2d8cf0}',
    '#oj-nav .oj-item.active:after{background:#2d8cf0}',

    // 图标：iView 的 <i class="ivu-icon"> 等价物，14px；右边距 10px 与主站图标到文字的距离一致
    '#oj-nav .oj-i{display:inline-block;font-family:oj-icons;font-size:14px;font-style:normal;font-weight:400;',
    'line-height:1;margin-right:10px;vertical-align:middle;speak:none}',
    '#oj-nav .oj-i-caret{display:inline-block;font-family:oj-icons;font-size:14px;font-style:normal;line-height:1;',
    'margin-left:6px;margin-right:8px;transition:transform .2s}',
    '#oj-nav .oj-item.open .oj-i-caret,#oj-nav .oj-right.open .oj-i-caret{transform:rotate(180deg)}',

    // 右侧：主站按钮 12px / padding 6px 15px / 高 32 / 圆角 32 / 间距 5px，右边距 10px
    '#oj-nav .oj-right{display:flex;align-items:center;flex:none;margin-left:auto;margin-right:10px;position:relative}',
    '#oj-nav .oj-btn{display:inline-flex;align-items:center;justify-content:center;margin-left:9px;',
    'padding:6px 15px;height:32px;border:1px solid #dddee1;border-radius:32px;background:#fff;',
    'color:#515a6e;font-size:12px;line-height:1;text-decoration:none;white-space:nowrap}',
    '#oj-nav .oj-btn:hover{color:#2d8cf0;border-color:#2d8cf0}',
    '#oj-nav .oj-user{display:flex;align-items:center;height:32px;padding:0 15px;',
    'color:#515a6e;font-size:18px;line-height:1;cursor:pointer}',
    '#oj-nav .oj-user:hover,#oj-nav .oj-right.open .oj-user{color:#2d8cf0}',

    // 二级菜单：iView Dropdown 是 padding 7px 16px、14px、hover #f3f3f3
    '#oj-nav .oj-dropdown{display:none;position:absolute;top:100%;left:0;min-width:132px;padding:6px 0;',
    'background:#fff;border-radius:4px;box-shadow:0 2px 8px rgba(0,0,0,.16);z-index:20}',
    '#oj-nav .oj-right .oj-dropdown{left:auto;right:0}',
    '#oj-nav .oj-item.open>.oj-dropdown,#oj-nav .oj-right.open .oj-dropdown{display:block}',
    '#oj-nav .oj-dropdown a{display:block;padding:7px 16px;color:#515a6e;font-size:14px;line-height:20px;',
    'text-decoration:none;white-space:nowrap}',
    '#oj-nav .oj-dropdown a:hover{background:#f3f3f3;color:#2d8cf0}',
    '#oj-nav .oj-sep{height:1px;margin:5px 0;background:#e8eaec}',

    // 窄屏：与主站一样收紧间距（主站在 1180px 以下菜单项间距不变，这里只做防溢出）
    '@media (max-width:1180px){#oj-nav .oj-item{padding:0 14px}}',
    '@media (max-width:980px){#oj-nav .oj-menu{overflow-x:auto;scrollbar-width:none}',
    '#oj-nav .oj-menu::-webkit-scrollbar{display:none}#oj-nav .oj-brand{display:none}}'
  ].join('')

  // 图标本身，与文字的间距由 .oj-i 的 margin-right 控制
  // （主站是 iView 的 6px 图标间距 + 模板里 Icon 与文字之间的空白节点 ≈ 3.9px，合计约 10px）
  function icon(name) {
    return '<i class="oj-i oj-i-' + name + '">' + ICONS[name] + '</i>'
  }

  function caret() {
    return '<i class="oj-i-caret">' + ICONS.caret + '</i>'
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
        caret() + '<div class="oj-dropdown">' + sub + '</div></li>'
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
            caret() + '<div class="oj-dropdown">' + items.join('') + '</div></div>'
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
