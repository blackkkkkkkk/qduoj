<template>
  <div id="header">
    <Menu theme="light" mode="horizontal" @on-select="handleRoute" :active-name="activeMenu" class="oj-menu">
      <div class="logo"><span>{{website.website_name}}</span></div>
      <template v-for="item in navItems">
        <Menu-item v-if="!item.children" :key="item.name" :name="item.name"
                   :data-nav-key="item.name" :class="{'nav-item-hidden': isNavHidden(item.name)}">
          <Icon :type="item.icon"></Icon>
          {{ item.label }}
        </Menu-item>
        <Submenu v-else :key="item.name" :name="item.name"
                 :data-nav-key="item.name" :class="{'nav-item-hidden': isNavHidden(item.name)}">
          <template slot="title">
            <Icon :type="item.icon"></Icon>
            {{ item.label }}
          </template>
          <Menu-item v-for="child in item.children" :key="child.name" :name="child.name">
            {{ child.label }}
          </Menu-item>
        </Submenu>
      </template>
      <div v-show="overflowNavItems.length" class="nav-overflow-drop"
           :class="{'active': hiddenNavActive || overflowOpen}" ref="overflowDrop">
        <button type="button" class="nav-overflow-btn" title="更多" @click.stop="toggleOverflow">...</button>
        <div v-if="overflowOpen" class="nav-overflow-panel" @click.stop>
          <ul class="nav-overflow-list">
            <li v-for="item in overflowNavItems" :key="item.name" class="nav-overflow-item"
                :class="{'active': isNavActive(item)}"
                @mouseenter="item.children ? openOverflowSub(item.name) : closeOverflowSub()">
              <template v-if="item.children">
                <div class="nav-overflow-label" @click="openOverflowSub(item.name)"
                     @mouseenter="openOverflowSub(item.name)">
                  <Icon :type="item.icon"></Icon>
                  <span>{{ item.label }}</span>
                  <span class="nav-overflow-arrow">›</span>
                </div>
                <ul v-show="overflowSubOpen === item.name" class="nav-overflow-sublist">
                  <li v-for="child in item.children" :key="child.name" class="nav-overflow-subitem"
                      :class="{'active': child.name === activeMenu}"
                      @click="selectOverflowItem(child.name)">
                    {{ child.label }}
                  </li>
                </ul>
              </template>
              <div v-else class="nav-overflow-label" @click="selectOverflowItem(item.name)">
                <Icon :type="item.icon"></Icon>
                <span>{{ item.label }}</span>
              </div>
            </li>
          </ul>
        </div>
      </div>
      <template v-if="!isAuthenticated">
        <div class="btn-menu">
          <Button type="ghost"
                  ref="loginBtn"
                  shape="circle"
                  @click="handleBtnClick('login')">{{$t('m.Login')}}
          </Button>
          <Button v-if="website.allow_register"
                  type="ghost"
                  shape="circle"
                  @click="handleBtnClick('register')"
                  style="margin-left: 5px;">{{$t('m.Register')}}
          </Button>
        </div>
      </template>
      <template v-else>
        <div class="nav-notify" :class="{ active: notifyOpen }" @click.stop>
          <button type="button" class="nav-bell" title="消息通知" @click.stop="toggleNotify">
            <svg class="bell-svg" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M12 22a2.2 2.2 0 0 0 2.2-2.2H9.8A2.2 2.2 0 0 0 12 22Zm7-6.2V10a7 7 0 0 0-5.2-6.8V2.8a1.8 1.8 0 1 0-3.6 0v.4A7 7 0 0 0 5 10v5.8l-1.7 1.7a.8.8 0 0 0 .5 1.4h16.4a.8.8 0 0 0 .5-1.4Z" fill="currentColor"/>
            </svg>
            <span v-if="unreadCount > 0" class="notify-badge">{{ unreadCount > 99 ? '99+' : unreadCount }}</span>
          </button>
          <div v-if="notifyOpen" class="notify-panel" @click.stop>
            <div class="notify-head">
              <span>消息通知</span>
              <button v-if="unreadCount > 0" type="button" class="notify-read-all" @click.stop="markAllNotificationsRead">全部已读</button>
            </div>
            <div v-if="!notifications.length" class="notify-empty">暂无消息通知</div>
            <div v-for="item in notifications" :key="item.id" class="notify-item"
                 :class="{ unread: !item.is_read }" @click.stop="openNotification(item)">
              <div class="notify-title">{{ item.title }}</div>
              <div class="notify-content">{{ item.content }}</div>
              <div class="notify-time">{{ formatNotifyTime(item.create_time) }}</div>
            </div>
          </div>
        </div>
        <Dropdown class="drop-menu" @on-click="handleRoute" placement="bottom" trigger="click">
          <Button type="text" class="drop-menu-title">{{ user.username }}<user-title :username="user.username"></user-title>
            <Icon type="arrow-down-b"></Icon>
          </Button>
          <Dropdown-menu slot="list">
            <Dropdown-item name="/user-home">{{$t('m.MyHome')}}</Dropdown-item>
            <Dropdown-item name="/status?myself=1">{{$t('m.MySubmissions')}}</Dropdown-item>
            <Dropdown-item name="/setting/profile">{{$t('m.Settings')}}</Dropdown-item>
            <Dropdown-item v-if="isAdminRole" name="/admin">{{$t('m.Management')}}</Dropdown-item>
            <Dropdown-item divided name="/logout">{{$t('m.Logout')}}</Dropdown-item>
          </Dropdown-menu>
        </Dropdown>
      </template>
    </Menu>
    <Modal v-model="modalVisible" :width="480" :closable="true" :title="modalTitle">
      <component :is="modalStatus.mode" v-if="modalVisible"></component>
      <div slot="footer" style="display: none"></div>
    </Modal>
  </div>
</template>

<script>
  import { mapGetters, mapActions } from 'vuex'
  import login from '@oj/views/user/Login'
  import register from '@oj/views/user/Register'
  import api from '@oj/api'

  // 课堂工具箱静态资源的缓存版本号。改过 static/classtool 下的页面后递增此值，
  // 浏览器就会重新拉取，而不是继续用本地缓存。
  const CLASSTOOL_VERSION = '20261226'

  export default {
    components: {
      login,
      register
    },
    data () {
      return {
        hiddenNames: [],
        navResizeTimer: null,
        overflowOpen: false,
        overflowSubOpen: '',
        notifications: [],
        unreadCount: 0,
        notifyOpen: false,
        notifyPollTimer: null
      }
    },
    mounted () {
      this.getProfile()
      this.$nextTick(() => this.layoutNav())
      window.addEventListener('resize', this.onNavResize)
      document.addEventListener('click', this.closeOverflow)
      window.addEventListener('click', this.closeNotifyPanel)
      this.loadNotifications()
      this.notifyPollTimer = setInterval(() => this.loadNotifications(), 30000)
    },
    beforeDestroy () {
      window.removeEventListener('resize', this.onNavResize)
      document.removeEventListener('click', this.closeOverflow)
      window.removeEventListener('click', this.closeNotifyPanel)
      if (this.notifyPollTimer) {
        clearInterval(this.notifyPollTimer)
        this.notifyPollTimer = null
      }
      if (this.navResizeTimer) {
        clearTimeout(this.navResizeTimer)
        this.navResizeTimer = null
      }
    },
    watch: {
      'user.username' () {
        this.$nextTick(() => this.layoutNav())
      },
      isAuthenticated (value) {
        this.$nextTick(() => this.layoutNav())
        if (value) {
          this.loadNotifications()
        } else {
          this.notifications = []
          this.unreadCount = 0
          this.notifyOpen = false
        }
      },
      'website.website_name' () {
        this.$nextTick(() => this.layoutNav())
      }
    },
    methods: {
      ...mapActions(['getProfile', 'changeModalStatus']),
      loadNotifications () {
        if (!this.isAuthenticated) return
        api.getNotifications().then(res => {
          const data = res.data.data || {}
          this.notifications = data.results || []
          this.unreadCount = data.unread_count || 0
        }, () => {})
      },
      toggleNotify () {
        this.notifyOpen = !this.notifyOpen
        this.closeOverflow()
        if (this.notifyOpen) this.loadNotifications()
      },
      closeNotifyPanel () {
        this.notifyOpen = false
      },
      markAllNotificationsRead () {
        this.notifications.forEach(item => { item.is_read = true })
        this.unreadCount = 0
        api.readAllNotifications().then(res => {
          const data = res.data.data || {}
          if (data.unread_count !== undefined) this.unreadCount = data.unread_count
        }, () => {})
      },
      openNotification (item) {
        const link = item.link
        this.notifyOpen = false
        if (!item.is_read) {
          item.is_read = true
          this.unreadCount = Math.max(0, this.unreadCount - 1)
          api.readNotification(item.id).then(res => {
            const data = res.data.data || {}
            if (data.unread_count !== undefined) this.unreadCount = data.unread_count
          }, () => {})
        }
        if (!link) return
        if (link.indexOf('/admin') === 0) {
          window.open(link, '_blank')
        } else {
          this.$router.push(link)
        }
      },
      formatNotifyTime (value) {
        if (!value) return ''
        const d = new Date(value)
        if (isNaN(d.getTime())) return ''
        const pad = n => (n < 10 ? '0' + n : '' + n)
        return (d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes())
      },
      onNavResize () {
        if (this.navResizeTimer) clearTimeout(this.navResizeTimer)
        this.navResizeTimer = setTimeout(() => {
          this.navResizeTimer = null
          this.layoutNav()
        }, 60)
      },
      // 单行导航：宽度足够时显示全部菜单；放不下的菜单项收进右侧“...”下拉
      layoutNav () {
        // 先全部显示再测量自然宽度，随后把放不下的项隐藏
        this.hiddenNames = []
        this.$nextTick(() => {
          const menu = this.$el.querySelector('.oj-menu')
          if (!menu) return
          const itemEls = Array.prototype.slice.call(menu.querySelectorAll('[data-nav-key]'))
          if (!itemEls.length) return
          const logoEl = menu.querySelector('.logo')
          const rightEls = menu.querySelectorAll('.drop-menu, .btn-menu, .nav-notify')
          const menuWidth = menu.clientWidth
          const logoWidth = logoEl ? logoEl.getBoundingClientRect().width : 0
          let rightWidth = 0
          rightEls.forEach(el => {
            if (el.offsetParent === null) return
            const rect = el.getBoundingClientRect()
            const style = window.getComputedStyle(el)
            const ml = style.marginLeft === 'auto' ? 0 : (parseFloat(style.marginLeft) || 0)
            const mr = style.marginRight === 'auto' ? 0 : (parseFloat(style.marginRight) || 0)
            rightWidth += rect.width + ml + mr
          })
          const items = itemEls.map(el => ({
            name: el.getAttribute('data-nav-key'),
            width: el.getBoundingClientRect().width
          }))
          const totalItemsWidth = items.reduce((sum, item) => sum + item.width, 0)
          if (logoWidth + totalItemsWidth + rightWidth <= menuWidth) {
            return
          }
          // 预留“...”按钮宽度（按钮自身带 margin）
          const OVERFLOW_WIDTH = 48
          const available = menuWidth - logoWidth - rightWidth - OVERFLOW_WIDTH
          let used = 0
          let overflowStarted = false
          const hidden = []
          items.forEach(item => {
            if (!overflowStarted && used + item.width <= available) {
              used += item.width
            } else {
              overflowStarted = true
              hidden.push(item.name)
            }
          })
          this.hiddenNames = hidden
          if (!hidden.length) this.closeOverflow()
        })
      },
      isNavHidden (name) {
        return this.hiddenNames.indexOf(name) !== -1
      },
      isNavActive (item) {
        return item.name === this.activeMenu ||
          (item.children || []).some(child => child.name === this.activeMenu)
      },
      toggleOverflow () {
        this.overflowOpen = !this.overflowOpen
        this.overflowSubOpen = ''
        this.notifyOpen = false
      },
      closeOverflow () {
        this.overflowOpen = false
        this.overflowSubOpen = ''
      },
      openOverflowSub (name) {
        this.overflowSubOpen = name
      },
      closeOverflowSub () {
        this.overflowSubOpen = ''
      },
      selectOverflowItem (name) {
        this.closeOverflow()
        this.handleRoute(name)
      },
      handleRoute (route) {
        // 算法动画与教师工具是 SPA 之外的原生页面，直接在当前页打开；
        // 工具箱入口带版本号，避免浏览器沿用旧缓存（旧缓存曾导致工具页跳外站的问题修不好）。
        if (route && route.indexOf('/static/classtool/') === 0) {
          window.location.href = '/static/classtool/index.html?v=' + CLASSTOOL_VERSION
        } else if (route && route.indexOf('/anim/') === 0) {
          window.location.href = route
        } else if (route && route.indexOf('admin') < 0) {
          this.$router.push(route)
        } else {
          window.open('/admin/')
        }
      },
      handleBtnClick (mode) {
        this.changeModalStatus({
          visible: true,
          mode: mode
        })
      }
    },
    computed: {
      ...mapGetters(['website', 'modalStatus', 'user', 'isAuthenticated', 'isAdminRole']),
      navItems () {
        const t = this.$t
        return [
          {name: '/', label: t('m.Home'), icon: 'home'},
          {name: '/problem', label: t('m.NavProblems'), icon: 'ios-keypad'},
          {name: '/contest', label: t('m.Contests'), icon: 'trophy'},
          {name: '/exam', label: '试卷', icon: 'ios-paper'},
          {name: '/class', label: t('m.Classes'), icon: 'ios-people'},
          // 当前 iView 版本的 ios-list-box 没有字形（渲染为空白），改用 ios-albums
          {name: '/exercise-center', label: '题单', icon: 'ios-albums'},
          {name: '/article', label: '文章', icon: 'ios-bookmarks'},
          {name: '/status', label: t('m.NavStatus'), icon: 'ios-pulse-strong'},
          {name: 'rank', label: t('m.Rank'), icon: 'podium', children: [
            {name: '/acm-rank', label: t('m.ACM_Rank')},
            {name: '/oi-rank', label: t('m.OI_Rank')}
          ]},
          {name: '/static/classtool/', label: '工具', icon: 'ios-briefcase'},
          {name: '/anim/animations/?v=20261203b', label: '算法动画', icon: 'ios-film'},
          {name: 'about', label: t('m.About'), icon: 'information-circled', children: [
            {name: '/about', label: t('m.Judger')},
            {name: '/FAQ', label: t('m.FAQ')}
          ]}
        ]
      },
      overflowNavItems () {
        return this.navItems.filter(item => this.isNavHidden(item.name))
      },
      hiddenNavActive () {
        return this.overflowNavItems.some(item =>
          item.name === this.activeMenu ||
          (item.children || []).some(child => child.name === this.activeMenu))
      },
      // 跟随路由变化
      activeMenu () {
        const route = this.$route
        // 试卷详情走的是 /class/paper/:paperId 路由，按来源高亮对应导航（试卷 / 比赛 / 班级）
        if (route.name === 'class-paper') {
          const query = route.query || {}
          if (query.exam_id) return '/exam'
          if (query.contest_id) return '/contest'
          if (query.exercise_id) return '/class'
          return '/exam'
        }
        return '/' + route.path.split('/')[1]
      },
      modalTitle () {
        if (this.modalStatus.mode === 'register') return '注册'
        return '登录'
      },
      modalVisible: {
        get () {
          return this.modalStatus.visible
        },
        set (value) {
          this.changeModalStatus({visible: value})
        }
      }
    }
  }
</script>

<style lang="less" scoped>
  #header {
    min-width: 300px;
    // 占据文档流高度并吸顶
    position: sticky;
    top: 0;
    left: 0;
    height: auto;
    width: 100%;
    z-index: 1000;
    background-color: #fff;
    box-shadow: 0 1px 5px 0 rgba(0, 0, 0, 0.1);
    .oj-menu {
      background: #fdfdfd;
      // 导航始终保持单行，放不下的菜单项由 JS 收进“...”下拉
      display: flex !important;
      flex-wrap: nowrap;
      align-items: center;
      height: 56px !important;
      line-height: 56px !important;
      white-space: nowrap !important;
      padding: 0 !important;
      &:after {
        display: none !important;
      }
      /deep/ .ivu-menu-item {
        float: none !important;
        flex: none;
        height: 56px !important;
        line-height: 56px !important;
        padding: 0 16px !important;
      }
      /deep/ .ivu-menu-submenu {
        float: none !important;
        flex: none;
        height: 56px !important;
        line-height: 56px !important;
        padding: 0 !important;
      }
      /deep/ .ivu-menu-submenu-title {
        height: 56px !important;
        line-height: 56px !important;
        padding: 0 16px !important;
      }
      /deep/ .nav-item-hidden {
        display: none !important;
      }
    }

    .nav-overflow-drop {
      flex: none;
      margin-right: 4px;
      height: 56px;
      display: flex;
      align-items: center;
      position: relative;
      .nav-overflow-btn {
        padding: 0 8px;
        height: 56px;
        line-height: 52px;
        font-size: 22px;
        font-weight: 700;
        font-family: inherit;
        letter-spacing: 1px;
        cursor: pointer;
        color: #515a6e;
        background: transparent;
        border: none;
      }
      &.active .nav-overflow-btn,
      &:hover .nav-overflow-btn {
        color: #2d8cf0;
      }
      .nav-overflow-panel {
        position: absolute;
        top: 56px;
        right: 0;
        min-width: 150px;
        padding: 6px 0;
        background: #fff;
        border-radius: 4px;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.2);
        z-index: 1001;
      }
      .nav-overflow-list,
      .nav-overflow-sublist {
        list-style: none;
        margin: 0;
        padding: 0;
      }
      .nav-overflow-item {
        position: relative;
      }
      .nav-overflow-label {
        display: flex;
        align-items: center;
        height: 36px;
        line-height: 36px;
        padding: 0 16px;
        font-size: 14px;
        color: #515a6e;
        cursor: pointer;
        white-space: nowrap;
        /deep/ .ivu-icon {
          margin-right: 6px;
          font-size: 16px;
        }
      }
      .nav-overflow-label:hover,
      .nav-overflow-subitem:hover {
        background: #f3f3f3;
        color: #2d8cf0;
      }
      .nav-overflow-item.active > .nav-overflow-label,
      .nav-overflow-subitem.active {
        color: #2d8cf0;
      }
      .nav-overflow-arrow {
        margin-left: 18px;
        margin-right: 0 !important;
        font-size: 18px !important;
        line-height: 1;
        color: #80848f;
      }
      .nav-overflow-sublist {
        position: absolute;
        top: -6px;
        right: 100%;
        min-width: 130px;
        padding: 6px 0;
        background: #fff;
        border-radius: 4px;
        box-shadow: 0 1px 6px rgba(0, 0, 0, 0.2);
        // 子菜单浮层与父项之间留一点缝隙，但鼠标滑过时不能断开
        margin-right: 2px;
        z-index: 1002;
      }
      .nav-overflow-subitem {
        height: 36px;
        line-height: 36px;
        padding: 0 16px;
        font-size: 14px;
        color: #515a6e;
        cursor: pointer;
        white-space: nowrap;
      }
    }

    .logo {
      margin-left: 20px;
      margin-right: 16px;
      font-size: 20px;
      float: none !important;
      line-height: 56px;
      flex: none;
    }

    .nav-notify {
      position: relative;
      flex: none;
      height: 56px;
      display: flex;
      align-items: center;
      margin-left: auto;
      margin-right: 4px;
      .nav-bell {
        position: relative;
        width: 38px;
        height: 38px;
        padding: 0;
        border: none;
        border-radius: 50%;
        background: transparent;
        color: #4a9cf5;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        &:hover {
          background: #f0f7ff;
        }
      }
      .bell-svg {
        width: 24px;
        height: 24px;
        display: block;
      }
      .notify-badge {
        position: absolute;
        top: 2px;
        right: 0;
        min-width: 16px;
        height: 16px;
        line-height: 16px;
        padding: 0 4px;
        box-sizing: border-box;
        border-radius: 8px;
        border: 1px solid #fff;
        background: #f5222d;
        color: #fff;
        font-size: 11px;
        font-weight: 600;
        text-align: center;
      }
      .notify-panel {
        position: absolute;
        top: 56px;
        right: 0;
        width: 330px;
        max-height: 420px;
        overflow-y: auto;
        background: #fff;
        border: 1px solid #eef0f2;
        border-radius: 8px;
        box-shadow: 0 6px 24px rgba(16, 24, 40, 0.18);
        z-index: 1100;
        text-align: left;
        line-height: 1.5;
        color: #333;
        white-space: normal;
      }
      .notify-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 11px 14px;
        border-bottom: 1px solid #eef0f2;
        font-size: 15px;
        font-weight: 600;
        color: #1f2329;
        .notify-read-all {
          border: none;
          background: transparent;
          color: #2d8cf0;
          font-size: 12px;
          font-weight: 400;
          cursor: pointer;
        }
      }
      .notify-empty {
        padding: 32px 14px;
        text-align: center;
        color: #9aa3af;
        font-size: 13px;
      }
      .notify-item {
        padding: 10px 14px;
        border-bottom: 1px solid #f2f3f5;
        cursor: pointer;
        &:hover {
          background: #f7f9fc;
        }
        &.unread {
          background: #f0f7ff;
          .notify-title {
            color: #2d8cf0;
          }
        }
        .notify-title {
          font-size: 14px;
          font-weight: 600;
          color: #1f2329;
          white-space: normal;
          word-break: break-word;
        }
        .notify-content {
          font-size: 12px;
          color: #666;
          margin-top: 4px;
          line-height: 1.6;
          word-break: break-word;
          white-space: normal;
        }
        .notify-time {
          font-size: 11px;
          color: #9aa3af;
          margin-top: 4px;
        }
      }
    }

    .drop-menu {
      float: none !important;
      margin-left: 0;
      margin-right: 20px;
      position: static !important;
      right: auto;
      flex: none;
      height: 56px;
      display: flex;
      align-items: center;
      &-title {
        font-size: 18px;
      }
    }
    .btn-menu {
      font-size: 16px;
      float: none !important;
      margin-left: auto;
      margin-right: 16px;
      flex: none;
      display: flex;
      align-items: center;
      height: 56px;
    }
  }

  .modal {
    &-title {
      font-size: 18px;
      font-weight: 600;
    }
  }
</style>
