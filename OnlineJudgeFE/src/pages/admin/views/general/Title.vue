<template>
  <div class="view title-view">
    <Panel title="称号管理">
      <div class="title-toolbar">
        <el-button type="primary" icon="el-icon-plus" @click="openCreate">新建称号</el-button>
        <span class="toolbar-tip">超级管理员可自定义称号名称、图标和背景颜色，并在下方授予用户；用户端会在用户名后展示对应的称号。</span>
      </div>
      <div v-loading="loadingTitles" class="title-grid">
        <div v-for="t in titles" :key="t.id" class="title-card">
          <div class="title-card-preview" :style="{ backgroundColor: t.bg_color || '#101c2e' }"><img :src="t.icon" alt=""></div>
          <div class="title-card-name">{{ t.name }}</div>
          <div class="title-card-count">已授予 {{ t.user_count }} 人</div>
          <div class="title-card-actions">
            <el-button size="mini" @click="openEdit(t)">编辑</el-button>
            <el-button size="mini" type="danger" @click="removeTitle(t)">删除</el-button>
          </div>
        </div>
        <div v-if="!titles.length && !loadingTitles" class="title-empty">还没有称号，点击「新建称号」创建第一个称号</div>
      </div>
    </Panel>

    <Panel title="用户称号授予">
      <div class="user-toolbar">
        <el-input v-model="keyword" placeholder="搜索用户名 / 姓名 / 邮箱" prefix-icon="el-icon-search"
                  clearable style="width: 280px" @keyup.enter.native="searchUsers" @clear="searchUsers"></el-input>
        <el-button type="primary" @click="searchUsers">搜索</el-button>
      </div>
      <el-table v-loading="loadingUsers" :data="users" style="width: 100%">
        <el-table-column prop="id" label="ID" width="80"></el-table-column>
        <el-table-column prop="username" label="用户名" min-width="140"></el-table-column>
        <el-table-column prop="real_name" label="姓名" min-width="110"></el-table-column>
        <el-table-column label="当前称号" min-width="190">
          <template slot-scope="{row}">
            <span v-if="row.title_info" class="assigned-title" :style="badgeStyle(row.title_info.bg_color)">
              <img :src="row.title_info.icon" alt=""><span>{{ row.title_info.name }}</span>
            </span>
            <span v-else class="unassigned">未授予</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130">
          <template slot-scope="{row}">
            <el-button size="mini" type="primary" @click="openAssign(row)">设置称号</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pager">
        <el-pagination layout="prev, pager, next" :page-size="pageSize" :total="total"
                       :current-page.sync="currentPage" @current-change="loadUsers"></el-pagination>
      </div>
    </Panel>

    <el-dialog :title="editingId ? '编辑称号' : '新建称号'" :visible.sync="titleDialogVisible"
               width="620px" :close-on-click-modal="false">
      <el-form label-width="86px">
        <el-form-item label="称号名称">
          <el-input v-model="titleForm.name" maxlength="32" show-word-limit placeholder="例如：初出茅庐"></el-input>
        </el-form-item>
        <el-form-item label="背景颜色">
          <div class="color-row">
            <input type="color" class="native-color" :value="titleForm.bg_color" @input="titleForm.bg_color = $event.target.value">
            <el-input v-model="titleForm.bg_color" maxlength="7" style="width: 120px" placeholder="#101c2e"></el-input>
            <div class="color-presets">
              <span v-for="c in presetColors" :key="c" class="color-dot" :style="{ backgroundColor: c }"
                    :class="{ active: sameColor(c, titleForm.bg_color) }" :title="c" @click="titleForm.bg_color = c"></span>
            </div>
          </div>
          <p class="color-hint">可自由选择任意颜色或点击预设色；称号文字颜色会根据背景自动调整对比度。</p>
        </el-form-item>
        <el-form-item label="称号图标">
          <div class="builtin-grid">
            <div v-for="badge in builtinBadges" :key="badge.icon" class="builtin-item"
                 :class="{active: titleForm.icon === badge.icon}" @click="titleForm.icon = badge.icon">
              <img :src="badge.icon" :alt="badge.name">
              <span>{{ badge.name }}</span>
            </div>
          </div>
          <div class="custom-row">
            <input ref="iconFile" type="file" accept="image/svg+xml,image/png,image/jpeg,image/webp,image/gif"
                   @change="onIconFileChange">
            <span class="hint">也可上传自定义图标（SVG/PNG/JPG/WebP/GIF，≤ 512KB）</span>
          </div>
          <div v-if="titleForm.icon" class="icon-preview" :style="badgeStyle(titleForm.bg_color)">
            <img :src="titleForm.icon" alt=""><span>{{ titleForm.name || '称号预览' }}</span>
          </div>
        </el-form-item>
      </el-form>
      <span slot="footer">
        <el-button @click="titleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="savingTitle" @click="saveTitle">保存</el-button>
      </span>
    </el-dialog>

    <el-dialog title="设置称号" :visible.sync="assignDialogVisible" width="440px" :close-on-click-modal="false">
      <p class="assign-target">用户：<b>{{ assignUser.username }}</b><span v-if="assignUser.real_name">（{{ assignUser.real_name }}）</span></p>
      <el-select v-model="assignTitleId" placeholder="请选择称号" style="width: 100%">
        <el-option :value="0" label="不授予称号（清除现有称号）"></el-option>
        <el-option v-for="t in titles" :key="t.id" :value="t.id" :label="t.name"></el-option>
      </el-select>
      <span slot="footer">
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="savingAssign" @click="saveAssign">确定</el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
  import api from '../../api'
  import {mapGetters} from 'vuex'

  export default {
    name: 'Title',
    data () {
      return {
        titles: [],
        loadingTitles: false,
        titleDialogVisible: false,
        editingId: null,
        titleForm: {name: '', icon: '', bg_color: '#101c2e'},
        savingTitle: false,
        presetColors: ['#101c2e', '#1f3a93', '#5b2c88', '#8b1e3f', '#b45309', '#0f766e',
          '#475569', '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#f8fafc'],
        builtinBadges: [
          {name: '初出茅庐（青铜）', icon: '/static/badges/01-bronze.svg'},
          {name: '刷题达人（蓝银）', icon: '/static/badges/02-silver.svg'},
          {name: 'AC 收割机（翡翠）', icon: '/static/badges/03-emerald.svg'},
          {name: '算法大师（紫晶）', icon: '/static/badges/04-amethyst.svg'},
          {name: '极速秒杀（赤焰）', icon: '/static/badges/05-flame.svg'},
          {name: '榜单王者（黄金）', icon: '/static/badges/06-gold.svg'}
        ],
        users: [],
        total: 0,
        currentPage: 1,
        pageSize: 10,
        keyword: '',
        loadingUsers: false,
        assignDialogVisible: false,
        assignUser: {},
        assignTitleId: 0,
        savingAssign: false
      }
    },
    computed: {
      ...mapGetters(['isSuperAdmin'])
    },
    mounted () {
      if (this.isSuperAdmin) {
        this.loadTitles()
        this.loadUsers()
      }
    },
    methods: {
      loadTitles () {
        this.loadingTitles = true
        api.getTitleList().then(res => {
          this.titles = res.data.data || []
          this.loadingTitles = false
        }, () => {
          this.loadingTitles = false
        })
      },
      loadUsers () {
        this.loadingUsers = true
        api.getUserList((this.currentPage - 1) * this.pageSize, this.pageSize, this.keyword).then(res => {
          const data = res.data.data || {}
          this.users = data.results || []
          this.total = data.total || 0
          this.loadingUsers = false
        }, () => {
          this.loadingUsers = false
        })
      },
      searchUsers () {
        this.currentPage = 1
        this.loadUsers()
      },
      openCreate () {
        this.editingId = null
        this.titleForm = {name: '', icon: '', bg_color: '#101c2e'}
        this.titleDialogVisible = true
      },
      openEdit (title) {
        this.editingId = title.id
        this.titleForm = {name: title.name, icon: title.icon, bg_color: title.bg_color || '#101c2e'}
        this.titleDialogVisible = true
      },
      badgeStyle (bgColor) {
        const raw = bgColor || '#101c2e'
        const match = /^#([0-9a-f]{6})$/i.exec(raw)
        if (!match) {
          return {backgroundColor: '#101c2e', color: '#dff6ff', borderColor: 'rgba(75, 227, 255, 0.5)'}
        }
        const hex = match[1]
        const r = parseInt(hex.slice(0, 2), 16)
        const g = parseInt(hex.slice(2, 4), 16)
        const b = parseInt(hex.slice(4, 6), 16)
        const luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        const light = luminance > 0.6
        return {
          backgroundColor: '#' + hex,
          color: light ? '#1f2329' : '#f4fbff',
          borderColor: light ? 'rgba(0, 0, 0, 0.18)' : 'rgba(255, 255, 255, 0.3)',
          boxShadow: '0 0 6px rgba(' + r + ', ' + g + ', ' + b + ', 0.35)'
        }
      },
      sameColor (a, b) {
        return String(a || '').toLowerCase() === String(b || '').toLowerCase()
      },
      onIconFileChange (e) {
        const file = e.target.files && e.target.files[0]
        if (!file) return
        const allowed = ['image/svg+xml', 'image/png', 'image/jpeg', 'image/webp', 'image/gif']
        if (allowed.indexOf(file.type) === -1) {
          this.$error('仅支持 SVG/PNG/JPG/WebP/GIF 图片')
          e.target.value = ''
          return
        }
        if (file.size > 512 * 1024) {
          this.$error('图标文件不能超过 512KB')
          e.target.value = ''
          return
        }
        const reader = new FileReader()
        reader.onload = () => {
          this.titleForm.icon = reader.result
        }
        reader.readAsDataURL(file)
        e.target.value = ''
      },
      saveTitle () {
        const name = (this.titleForm.name || '').trim()
        if (!name) {
          this.$error('请输入称号名称')
          return
        }
        if (!this.titleForm.icon) {
          this.$error('请选择内置徽章或上传自定义图标')
          return
        }
        const bgColor = String(this.titleForm.bg_color || '').trim()
        if (!/^#[0-9a-fA-F]{6}$/.test(bgColor)) {
          this.$error('背景颜色格式不正确，请使用 #RRGGBB 格式，例如 #101c2e')
          return
        }
        this.savingTitle = true
        const payload = {name, icon: this.titleForm.icon, bg_color: bgColor.toUpperCase()}
        const request = this.editingId
          ? api.updateTitle({id: this.editingId, ...payload})
          : api.createTitle(payload)
        request.then(() => {
          this.savingTitle = false
          this.titleDialogVisible = false
          this.loadTitles()
          this.loadUsers()
        }, () => {
          this.savingTitle = false
        })
      },
      removeTitle (title) {
        this.$confirm(`确定删除称号「${title.name}」吗？已授予该称号的用户将不再显示此称号。`, '删除称号', {
          type: 'warning'
        }).then(() => {
          api.deleteTitle(title.id).then(() => {
            this.loadTitles()
            this.loadUsers()
          }, () => {})
        }).catch(() => {})
      },
      openAssign (row) {
        this.assignUser = row
        this.assignTitleId = row.title_id || 0
        this.assignDialogVisible = true
      },
      saveAssign () {
        this.savingAssign = true
        api.assignTitle({
          user_id: this.assignUser.id,
          title_id: this.assignTitleId || null
        }).then(() => {
          this.savingAssign = false
          this.assignDialogVisible = false
          this.loadUsers()
          this.loadTitles()
        }, () => {
          this.savingAssign = false
        })
      }
    }
  }
</script>

<style scoped lang="less">
  .title-toolbar {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 16px;
    .toolbar-tip {
      color: #909399;
      font-size: 12px;
    }
  }
  .title-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
    gap: 16px;
    min-height: 80px;
  }
  .title-card {
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    color: #e8f4ff;
    background: radial-gradient(circle at 20% 0%, rgba(75, 227, 255, 0.12), transparent 45%),
      linear-gradient(160deg, #0b1320, #16243a);
    border: 1px solid rgba(75, 227, 255, 0.25);
    box-shadow: 0 4px 14px rgba(10, 20, 35, 0.15);
  }
  .title-card-preview {
    height: 110px;
    border-radius: 10px;
    margin-bottom: 6px;
    background-color: #101c2e;
    display: flex;
    align-items: center;
    justify-content: center;
    img {
      max-width: 96px;
      max-height: 108px;
    }
  }
  .title-card-name {
    font-size: 16px;
    font-weight: 600;
    margin-top: 4px;
    word-break: break-all;
  }
  .title-card-count {
    color: #8ea5c2;
    font-size: 12px;
    margin: 6px 0 10px;
  }
  .title-card-actions {
    display: flex;
    justify-content: center;
    gap: 8px;
  }
  .title-empty {
    color: #909399;
    padding: 24px;
    text-align: center;
    grid-column: 1 / -1;
  }
  .user-toolbar {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 14px;
  }
  .assigned-title {
    display: inline-flex;
    align-items: center;
    vertical-align: middle;
    padding: 2px 8px 2px 3px;
    border-radius: 12px;
    background-color: #101c2e;
    color: #dff6ff;
    font-size: 12px;
    img {
      width: 18px;
      height: 20px;
      margin-right: 4px;
      object-fit: contain;
    }
  }
  .unassigned {
    color: #c0c4cc;
  }
  .pager {
    margin-top: 14px;
    text-align: right;
  }
  .builtin-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }
  .builtin-item {
    cursor: pointer;
    border: 1px solid #dcdfe6;
    border-radius: 8px;
    padding: 8px 4px;
    text-align: center;
    background: #fafafa;
    img {
      width: 52px;
      height: 58px;
      object-fit: contain;
      display: block;
      margin: 0 auto 2px;
    }
    span {
      font-size: 12px;
      color: #606266;
    }
    &.active {
      border-color: #409eff;
      background: #ecf5ff;
      box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.18);
    }
  }
  .custom-row {
    margin-top: 10px;
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    .hint {
      color: #909399;
      font-size: 12px;
    }
  }
  .color-row {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
  }
  .native-color {
    width: 42px;
    height: 34px;
    padding: 2px;
    border: 1px solid #dcdfe6;
    border-radius: 6px;
    background: #fff;
    cursor: pointer;
  }
  .color-presets {
    display: inline-flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
  }
  .color-dot {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    border: 2px solid #fff;
    box-shadow: 0 0 0 1px #dcdfe6;
    cursor: pointer;
    box-sizing: border-box;
    &.active {
      box-shadow: 0 0 0 2px #409eff;
    }
  }
  .color-hint {
    margin: 6px 0 0;
    color: #909399;
    font-size: 12px;
    line-height: 1.6;
  }
  .icon-preview {
    margin-top: 12px;
    display: inline-flex;
    align-items: center;
    padding: 4px 12px 4px 4px;
    border-radius: 18px;
    border: 1px solid rgba(255, 255, 255, 0.25);
    font-size: 14px;
    font-weight: 500;
    img {
      width: 36px;
      height: 40px;
      object-fit: contain;
      margin-right: 4px;
    }
  }
  .assign-target {
    margin: 0 0 14px;
  }
</style>
