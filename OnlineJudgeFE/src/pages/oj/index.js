import 'babel-polyfill'
import Vue from 'vue'
import App from './App.vue'
import router from './router'
import store from '@/store'
import i18n from '@/i18n'
import VueClipboard from 'vue-clipboard2'
import VueAnalytics from 'vue-analytics'
import { GOOGLE_ANALYTICS_ID } from '@/utils/constants'

import Alert from 'iview/src/components/alert'
import BackTop from 'iview/src/components/back-top'
import Button from 'iview/src/components/button'
import ButtonGroup from 'iview/src/components/button-group'
import Card from 'iview/src/components/card'
import Carousel from 'iview/src/components/carousel'
import CarouselItem from 'iview/src/components/carousel-item'
import Checkbox from 'iview/src/components/checkbox'
import CheckboxGroup from 'iview/src/components/checkbox-group'
import Col from 'iview/src/components/col'
import DatePicker from 'iview/src/components/date-picker'
import Dropdown from 'iview/src/components/dropdown'
import DropdownItem from 'iview/src/components/dropdown-item'
import DropdownMenu from 'iview/src/components/dropdown-menu'
import Footer from 'iview/src/components/footer'
import Form from 'iview/src/components/form'
import FormItem from 'iview/src/components/form-item'
import Header from 'iview/src/components/header'
import Icon from 'iview/src/components/icon'
import Input from 'iview/src/components/input'
import InputNumber from 'iview/src/components/input-number'
import LoadingBar from 'iview/src/components/loading-bar'
import Menu from 'iview/src/components/menu'
import MenuItem from 'iview/src/components/menu-item'
import Message from 'iview/src/components/message'
import Modal from 'iview/src/components/modal'
import Notice from 'iview/src/components/notice'
import Option from 'iview/src/components/option'
import Page from 'iview/src/components/page'
import Poptip from 'iview/src/components/poptip'
import Radio from 'iview/src/components/radio'
import RadioGroup from 'iview/src/components/radio-group'
import Row from 'iview/src/components/row'
import Select from 'iview/src/components/select'
import Spin from 'iview/src/components/spin'
import Submenu from 'iview/src/components/submenu'
import TabPane from 'iview/src/components/tab-pane'
import Table from 'iview/src/components/table'
import Tabs from 'iview/src/components/tabs'
import Tag from 'iview/src/components/tag'
import Tooltip from 'iview/src/components/tooltip'
import Upload from 'iview/src/components/upload'
import Switch from 'iview/src/components/switch'
import iviewLocale from 'iview/src/locale'
import 'iview/dist/styles/iview.css'

import Panel from '@oj/components/Panel.vue'
import UserTitle from '@oj/components/UserTitle.vue'
import VerticalMenu from '@oj/components/verticalMenu/verticalMenu.vue'
import VerticalMenuItem from '@oj/components/verticalMenu/verticalMenu-item.vue'
import '@/styles/index.less'

import highlight from '@/plugins/highlight'
import katex from '@/plugins/katex'
import filters from '@/utils/filters.js'

import ECharts from 'vue-echarts/components/ECharts.vue'
import 'echarts/lib/chart/bar'
import 'echarts/lib/chart/line'
import 'echarts/lib/chart/pie'
import 'echarts/lib/component/title'
import 'echarts/lib/component/grid'
import 'echarts/lib/component/dataZoom'
import 'echarts/lib/component/legend'
import 'echarts/lib/component/tooltip'
import 'echarts/lib/component/toolbox'
import 'echarts/lib/component/markPoint'

// register global utility filters.
Object.keys(filters).forEach(key => {
  Vue.filter(key, filters[key])
})

Vue.config.productionTip = false
iviewLocale.i18n((key, value) => i18n.t(key, value))

const iviewComponents = {
  Alert,
  BackTop,
  Button,
  ButtonGroup,
  Card,
  Carousel,
  CarouselItem,
  Checkbox,
  CheckboxGroup,
  Col,
  DatePicker,
  Dropdown,
  DropdownItem,
  DropdownMenu,
  Footer,
  Form,
  FormItem,
  Header,
  Icon,
  Input,
  InputNumber,
  Menu,
  MenuItem,
  Modal,
  Option,
  Page,
  Poptip,
  Radio,
  RadioGroup,
  Row,
  Select,
  Spin,
  Submenu,
  Switch,
  TabPane,
  Table,
  Tabs,
  Tag,
  Tooltip,
  Upload
}
Object.keys(iviewComponents).forEach((name) => {
  Vue.component(name, iviewComponents[name])
})
// iView 的 Switch 官方模板标签是 <i-switch>，补注册别名（否则 i-switch 不渲染）
Vue.component('iSwitch', Switch)

Vue.prototype.$Loading = LoadingBar
Vue.prototype.$Message = Message
Vue.prototype.$Modal = Modal
Vue.prototype.$Notice = Notice

Vue.use(VueClipboard)
Vue.use(highlight)
Vue.use(katex)
Vue.use(VueAnalytics, {
  id: GOOGLE_ANALYTICS_ID,
  router
})

Vue.component('ECharts', ECharts)
Vue.component(VerticalMenu.name, VerticalMenu)
Vue.component(VerticalMenuItem.name, VerticalMenuItem)
Vue.component(Panel.name, Panel)
Vue.component(UserTitle.name, UserTitle)

// 注册全局消息提示
Vue.prototype.$Message.config({
  duration: 2
})
Vue.prototype.$error = (s) => Vue.prototype.$Message.error(s)
Vue.prototype.$info = (s) => Vue.prototype.$Message.info(s)
Vue.prototype.$success = (s) => Vue.prototype.$Message.success(s)
// 纯文本场景（确认弹窗、输入框占位符等）展示“用户名 + 称号名称”
Vue.prototype.$usernameWithTitle = (username) => {
  const titleMap = store.state.userTitleMap || {}
  const title = titleMap[username]
  return title ? username + ' [' + title.name + ']' : username
}


// 兜底：若入口页引用了已被删除的 chunk（旧 HTML + 新部署），自动强刷一次
;(function chunkGuard () {
  const KEY = 'oj_chunk_reload_at'
  window.addEventListener('error', (e) => {
    const target = e && e.target
    const msg = (e && e.message) || ''
    const isScript = target && target.tagName === 'SCRIPT' && /\/static\/js\//.test(target.src || '')
    const isChunk = /Loading (CSS )?chunk|ChunkLoadError/i.test(msg)
    if (!isScript && !isChunk) return
    const last = Number(sessionStorage.getItem(KEY) || 0)
    if (Date.now() - last < 15000) return
    sessionStorage.setItem(KEY, String(Date.now()))
    location.reload()
  }, true)
})()

// PWA：注册 Service Worker（仅生产环境）
if (process.env.NODE_ENV === 'production' && 'serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js', {updateViaCache: 'none'}).catch(() => undefined)
  })
}

new Vue(Vue.util.extend({router, store, i18n}, App)).$mount('#app')
