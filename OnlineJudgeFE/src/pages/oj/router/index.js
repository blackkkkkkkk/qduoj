import Vue from 'vue'
import VueRouter from 'vue-router'
import routes from './routes'
import storage from '@/utils/storage'
import {STORAGE_KEY} from '@/utils/constants'
import {sync} from 'vuex-router-sync'
import {types, default as store} from '../../../store'
import api from '@oj/api'

Vue.use(VueRouter)

const router = new VueRouter({
  mode: 'history',
  scrollBehavior (to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return {x: 0, y: 0}
    }
  },
  routes
})

// 全局身份确认
router.beforeEach(async (to, from, next) => {
  Vue.prototype.$Loading.start()
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!storage.get(STORAGE_KEY.AUTHED)) {
      // 本地标记缺失时向服务端确认登录态（如从算法动画等静态页跳回主站）：
      // session 仍有效则直接放行，避免误跳首页、需要点第二次。
      try {
        const res = await api.getUserInfo()
        const profile = (res.data && res.data.data) || {}
        if (profile.user && profile.user.id) {
          storage.set(STORAGE_KEY.AUTHED, true)
          store.commit(types.CHANGE_PROFILE, {profile})
          next()
          return
        }
      } catch (e) {
        // 未登录或接口异常，走下面的登录提示
      }
      Vue.prototype.$error('Please login first')
      store.commit(types.CHANGE_MODAL_STATUS, {mode: 'login', visible: true})
      next({
        name: 'home'
      })
    } else {
      next()
    }
  } else {
    next()
  }
})

router.afterEach((to, from, next) => {
  Vue.prototype.$Loading.finish()
})

sync(store, router)

export default router
