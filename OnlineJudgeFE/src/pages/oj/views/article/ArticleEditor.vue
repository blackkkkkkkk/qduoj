<template>
  <div class="article-editor-page">
    <header class="editor-header">
      <div class="brand" @click="goBack">{{ website.website_name || '信息学oj' }}</div>
      <button type="button" class="back-btn" @click="goBack"><span class="back-arrow">‹</span> 返回</button>
      <div class="title-wrap">
        <input v-model="form.title" class="title-input" maxlength="100" autocomplete="off"
               placeholder="请输入文章标题（5~100个字）" @keyup="updateCursor"/>
        <span class="title-count">{{ form.title.length }}/100</span>
      </div>
      <div class="header-right">
        <label v-if="!isEditMode || isAdminRole" class="visibility-field" title="选择文章是否公开">是否公开
          <select v-model="form.visible" class="native-select" @change="visibilityTouched = true">
            <option :value="false">仅自己可见</option>
            <option :value="true">{{ isAdminRole ? '公开' : '申请公开（需管理员审核）' }}</option>
          </select>
        </label>
        <div class="tag-field" :class="{ open: tagMenuOpen }">
          <span class="tag-field-label">标签</span>
          <div class="tag-select-box" title="选择文章标签（可多选）" @click.stop="tagMenuOpen = !tagMenuOpen">
            <span v-for="tag in form.tags" :key="tag" class="selected-tag">
              {{ tag }}<span class="tag-remove" @click.stop="removeTag(tag)">×</span>
            </span>
            <span v-if="!form.tags.length" class="tag-placeholder">请选择标签</span>
            <span class="tag-caret">⌄</span>
          </div>
          <div v-if="tagMenuOpen" class="tag-dropdown" @click.stop>
            <div v-if="!categories.length" class="tag-empty">暂无可选标签</div>
            <label v-for="cat in categories" :key="cat" class="tag-option" :class="{ checked: isTagSelected(cat) }">
              <input type="checkbox" :checked="isTagSelected(cat)" @change="toggleTag(cat)">
              <span>{{ cat }}</span>
            </label>
            <div class="tag-dropdown-footer">
              <span>已选 {{ form.tags.length }} / 10</span>
              <button type="button" @click="tagMenuOpen = false">完成</button>
            </div>
          </div>
        </div>
        <label v-if="isAdminRole" class="pin-toggle"><input v-model="form.pinned" type="checkbox"> 置顶</label>
        <div class="avatar" title="当前用户">
          <img v-if="profile.avatar" :src="profile.avatar" alt="">
          <span v-else>{{ (user.username || 'U').slice(0, 1).toUpperCase() }}</span>
        </div>
      </div>
    </header>

    <div class="editor-workspace">
      <main class="editor-card" :class="{ 'is-expanded': expanded }">
        <div class="editor-topbar">
          <div class="mode-tabs">
            <button type="button" :class="{ active: mode === 'edit' && !richMode }" @click="switchMode('edit')">
              <span class="tab-icon">M↓</span> Markdown
            </button>
            <button type="button" :class="{ active: mode === 'compare' && !richMode }" @click="switchMode('compare')">
              <span class="tab-icon">◫</span> 对比
            </button>
            <button type="button" :class="{ active: mode === 'preview' && !richMode }" @click="switchMode('preview')">
              <span class="tab-icon">◉</span> 预览
            </button>
          </div>
          <button type="button" class="rich-toggle" :class="{ active: richMode }" @click="toggleRichMode">
            ⇄ {{ richMode ? '返回 Markdown 编辑器' : '使用富文本编辑器' }}
          </button>
        </div>

        <div class="format-toolbar">
          <Dropdown trigger="click" class="fmt-dropdown heading-dropdown" @on-click="handleHeading">
            <button type="button" class="fmt-btn" title="标题级别">H 标题 <span class="caret">⌄</span></button>
            <Dropdown-menu slot="list">
              <Dropdown-item name="p">正文</Dropdown-item>
              <Dropdown-item name="h1" divided>标题 1</Dropdown-item>
              <Dropdown-item name="h2">标题 2</Dropdown-item>
              <Dropdown-item name="h3">标题 3</Dropdown-item>
              <Dropdown-item name="h4">标题 4</Dropdown-item>
              <Dropdown-item name="h5">标题 5</Dropdown-item>
              <Dropdown-item name="h6">标题 6</Dropdown-item>
            </Dropdown-menu>
          </Dropdown>
          <button type="button" class="fmt-btn fmt-letter fmt-bold" title="粗体" @mousedown.prevent="applyBold">B</button>
          <button type="button" class="fmt-btn fmt-letter fmt-italic" title="斜体" @mousedown.prevent="applyItalic">I</button>
          <button type="button" class="fmt-btn fmt-letter fmt-underline" title="下划线" @mousedown.prevent="applyUnderline">U</button>
          <button type="button" class="fmt-btn fmt-letter fmt-strike" title="删除线" @mousedown.prevent="applyStrike">S</button>
          <button type="button" class="fmt-btn fmt-code" title="行内代码" @mousedown.prevent="applyInlineCode">‹/›</button>
          <span class="fmt-divider"></span>
          <Dropdown trigger="click" class="fmt-dropdown list-dropdown" @on-click="handleList">
            <button type="button" class="fmt-btn">☰ 列表 <span class="caret">⌄</span></button>
            <Dropdown-menu slot="list">
              <Dropdown-item name="ul">无序列表</Dropdown-item>
              <Dropdown-item name="ol">有序列表</Dropdown-item>
              <Dropdown-item name="task">待办列表</Dropdown-item>
            </Dropdown-menu>
          </Dropdown>
          <button type="button" class="fmt-btn" title="引用" @mousedown.prevent="handleFormatMenu('quote')">❝ 引用</button>
          <Dropdown trigger="click" class="fmt-dropdown code-dropdown" @on-click="handleCodeMenu">
            <button type="button" class="fmt-btn">‹/› 代码块 <span class="caret">⌄</span></button>
            <Dropdown-menu slot="list">
              <Dropdown-item name="inline">行内代码</Dropdown-item>
              <Dropdown-item name="block" divided>代码块（自动识别）</Dropdown-item>
              <Dropdown-item name="block-text">代码块（纯文本）</Dropdown-item>
              <Dropdown-item name="block-cpp">C++</Dropdown-item>
              <Dropdown-item name="block-java">Java</Dropdown-item>
              <Dropdown-item name="block-python">Python</Dropdown-item>
              <Dropdown-item name="block-javascript">JavaScript</Dropdown-item>
              <Dropdown-item name="block-typescript">TypeScript</Dropdown-item>
              <Dropdown-item name="block-csharp">C#</Dropdown-item>
              <Dropdown-item name="block-go">Go</Dropdown-item>
              <Dropdown-item name="block-rust">Rust</Dropdown-item>
              <Dropdown-item name="block-php">PHP</Dropdown-item>
              <Dropdown-item name="block-sql">SQL</Dropdown-item>
              <Dropdown-item name="block-bash">Bash</Dropdown-item>
              <Dropdown-item name="block-html">HTML / XML</Dropdown-item>
              <Dropdown-item name="block-css">CSS</Dropdown-item>
              <Dropdown-item name="block-json">JSON</Dropdown-item>
              <Dropdown-item name="block-more">更多语言…</Dropdown-item>
            </Dropdown-menu>
          </Dropdown>
          <button type="button" class="fmt-btn" title="插入表格" @mousedown.prevent="handleFormatMenu('table')">▦ 表格</button>
          <button type="button" class="fmt-btn" title="插入分割线" @mousedown.prevent="handleFormatMenu('divider')">— 分割线</button>
          <span class="fmt-divider"></span>
          <button type="button" class="fmt-btn fmt-icon" title="插入图片" :disabled="uploadingImage" @mousedown.prevent="chooseImage">▧</button>
          <button type="button" class="fmt-btn fmt-icon" title="插入链接" @mousedown.prevent="insertLink">⛓</button>
          <Dropdown trigger="click" class="fmt-dropdown more-format-dropdown" @on-click="handleMoreFormat">
            <button type="button" class="fmt-btn">更多格式 <span class="caret">⌄</span></button>
            <Dropdown-menu slot="list">
              <Dropdown-item name="highlight">高亮</Dropdown-item>
              <Dropdown-item name="subscript">下标</Dropdown-item>
              <Dropdown-item name="superscript">上标</Dropdown-item>
            </Dropdown-menu>
          </Dropdown>
          <span class="fmt-divider"></span>
          <button type="button" class="fmt-btn" @click="showHistory">◷ 历史版本</button>
          <Dropdown trigger="click" class="fmt-dropdown" @on-click="handleMoreMenu">
            <button type="button" class="fmt-btn">更多操作 <span class="caret">⌄</span></button>
            <Dropdown-menu slot="list">
              <Dropdown-item name="importMd">导入 Markdown 文件</Dropdown-item>
              <Dropdown-item name="exportMd">导出 Markdown 文件</Dropdown-item>
              <Dropdown-item name="clear" divided>清空内容</Dropdown-item>
            </Dropdown-menu>
          </Dropdown>
        </div>

        <div v-if="!richMode" class="editor-body" :class="mode">
          <div v-show="mode !== 'preview'" class="source-pane">
            <textarea ref="editor" v-model="form.content" class="md-textarea" spellcheck="false"
                      placeholder="请输入 Markdown 内容，例如：&#10;# 标题&#10;&#10;这里是正文，支持 **粗体**、*斜体*、`代码`、列表和代码块。"
                      @input="onContentInput" @keyup="updateCursor" @click="updateCursor"
                      @keydown.tab.prevent="insertTab"></textarea>
          </div>
          <div v-show="mode !== 'edit'" ref="preview" class="preview-pane">
            <div v-if="form.content" class="markdown-body preview-content" v-html="previewHtml" v-highlight></div>
            <div v-else class="preview-empty">
              <div class="preview-empty-icon">⌘</div>
              <p>预览区域</p>
              <p class="preview-empty-sub">在左侧输入 Markdown 内容，这里会实时显示排版效果</p>
            </div>
          </div>
        </div>

        <div v-else class="editor-body rich-mode">
          <div v-show="mode !== 'preview'" class="rich-pane">
            <div ref="richEditor" class="rich-editor" contenteditable="true"
                 @input="syncRichContent" @keyup="syncRichContent"></div>
          </div>
          <div v-show="mode !== 'edit'" class="preview-pane rich-preview">
            <div class="markdown-body preview-content" v-html="form.content" v-highlight></div>
          </div>
        </div>

        <footer class="editor-statusbar">
          <div class="status-info">
            <template v-if="!richMode">
              <div class="status-line">
                <span class="status-tag">Markdown</span>
                <span>{{ mdChars }} 字数</span>
                <span>{{ mdLines }} 行数</span>
                <span>当前行 {{ cursor.line }}，当前列 {{ cursor.col }}</span>
              </div>
              <div class="status-line status-line-second">
                <span class="status-tag">HTML</span>
                <span>{{ htmlChars }} 字数</span>
                <span>{{ htmlParagraphs }} 段落</span>
                <span v-if="savedAt" class="saved-at">本地草稿：{{ savedAt }}</span>
              </div>
            </template>
            <template v-else>
              <div class="status-line">
                <span class="status-tag">富文本</span>
                <span>{{ htmlChars }} 字数</span>
                <span>{{ htmlParagraphs }} 段落</span>
                <span v-if="savedAt" class="saved-at">本地草稿：{{ savedAt }}</span>
              </div>
              <div class="status-line status-line-second">所见即所得模式，发布后会保留当前排版格式</div>
            </template>
          </div>
          <div class="status-actions">
            <span v-if="!isAdminRole" class="visibility-tip">{{ isEditMode ? '学生笔记公开需向管理员申请审核' : (form.visible ? '发布后将自动提交公开申请，管理员审核通过后公开' : '发布后仅自己可见，之后可在「我的文章」申请公开') }}</span>
            <button type="button" class="draft-btn" @click="saveDraft">保存草稿 <span class="caret">⌄</span></button>
            <button type="button" class="publish-btn" :disabled="publishing" @click="publish">
              {{ publishing ? (isEditMode ? '保存中...' : '发布中...') : (isEditMode ? '保存修改' : '发布文章') }}
            </button>
          </div>
        </footer>

        <div v-if="tocOpen" class="toc-panel">
          <div class="toc-head">
            <span>目录</span>
            <button type="button" @click="tocOpen = false">×</button>
          </div>
          <div v-if="!tocItems.length" class="toc-empty">暂无标题，输入以 # 开头的标题后会显示在这里</div>
          <button v-for="(item, index) in tocItems" :key="index" type="button" class="toc-item"
                  :style="{ paddingLeft: (12 + (item.level - 1) * 12) + 'px' }"
                  @click="scrollToHeading(index)">{{ item.text }}</button>
        </div>
      </main>

      <aside class="editor-rail">
        <button type="button" class="rail-btn" @click="toggleExpand">
          <span class="rail-icon">⤢</span>
          <span>{{ expanded ? '收起' : '展开' }}</span>
        </button>
        <button type="button" class="rail-btn" :class="{ active: tocOpen }" @click="tocOpen = !tocOpen">
          <span class="rail-icon">☰</span>
          <span>目录</span>
        </button>
      </aside>
    </div>

    <input ref="imageInput" type="file" accept="image/png,image/jpeg,image/gif,image/bmp,image/webp"
           class="hidden-file" @change="handleImageFile">
    <input ref="mdInput" type="file" accept=".md,.markdown,.txt"
           class="hidden-file" @change="handleImportFile">

    <transition name="toast-fade">
      <div v-if="toast.visible" class="editor-toast" :class="toast.type">{{ toast.text }}</div>
    </transition>
  </div>
</template>

<script>
  import api from '@oj/api'
  import {renderMarkdown} from '@/utils/markdown'
  import {mapGetters} from 'vuex'

  const DRAFT_PREFIX = 'oj_article_draft_'

  function escapeHtml (text) {
    return String(text || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
  }

  export default {
    name: 'ArticleEditor',
    data () {
      return {
        categories: ['公告', '教程', '经验分享'],
        form: {title: '', category: '公告', content: '', pinned: false, visible: true, tags: ['公告']},
        tagMenuOpen: false,
        visibilityTouched: false,
        mode: 'compare',
        richMode: false,
        publishing: false,
        uploadingImage: false,
        expanded: false,
        tocOpen: false,
        cursor: {line: 1, col: 0},
        savedAt: '',
        trackedUploads: [],
        cleanupTimer: null,
        articleLoadStarted: false,
        toast: {visible: false, text: '', type: 'success'},
        toastTimer: null
      }
    },
    computed: {
      ...mapGetters(['profile', 'user', 'website', 'isAdminRole']),
      editArticleId () {
        return this.$route.params.articleID || null
      },
      isEditMode () {
        return !!this.editArticleId
      },
      draftKey () {
        const uid = this.user.id || this.user.username || 'guest'
        return DRAFT_PREFIX + uid + (this.editArticleId ? '_edit_' + this.editArticleId : '')
      },
      previewHtml () {
        return renderMarkdown(this.form.content || '')
      },
      mdChars () {
        return (this.form.content || '').replace(/\s/g, '').length
      },
      mdLines () {
        return (this.form.content || '').split('\n').length
      },
      htmlText () {
        return (this.previewHtml || '')
          .replace(/<[^>]*>/g, ' ')
          .replace(/&nbsp;/g, ' ')
          .replace(/&lt;/g, '<')
          .replace(/&gt;/g, '>')
          .replace(/&amp;/g, '&')
          .replace(/&quot;/g, '"')
      },
      htmlChars () {
        return this.htmlText.replace(/\s/g, '').length
      },
      htmlParagraphs () {
        return (this.previewHtml.match(/<(p|h[1-6]|li|pre|blockquote|td|th)[\s>]/g) || []).length
      },
      tocItems () {
        const items = []
        const lines = (this.form.content || '').split('\n')
        lines.forEach((line, index) => {
          if (this.richMode) return
          const match = line.match(/^(#{1,6})\s+(.+)$/)
          if (match) {
            items.push({level: match[1].length, text: match[2].replace(/[*_`~]/g, '').trim(), line: index + 1})
          }
        })
        return items
      }
    },
    watch: {
      isAdminRole: {
        immediate: true,
        handler (value) {
          if (this.isEditMode || this.visibilityTouched) return
          this.form.visible = !!value
        }
      },
      'user.username' () {
        if (this.isEditMode && !this.articleLoadStarted) this.loadArticle()
      }
    },
    mounted () {
      this.loadCategories()
      if (this.isEditMode) {
        this.loadArticle()
      } else {
        this.loadDraft()
      }
      window.addEventListener('keydown', this.onGlobalKeydown)
      document.addEventListener('click', this.closeTagMenu)
    },
    beforeDestroy () {
      window.removeEventListener('keydown', this.onGlobalKeydown)
      document.removeEventListener('click', this.closeTagMenu)
      if (this.toastTimer) clearTimeout(this.toastTimer)
      this.clearToastTimer()
      if (this.cleanupTimer) {
        clearTimeout(this.cleanupTimer)
        this.cleanupTimer = null
        this.cleanupRemovedUploads()
      }
    },
    methods: {
      clearToastTimer () {
        if (this.toastTimer) {
          clearTimeout(this.toastTimer)
          this.toastTimer = null
        }
      },
      showToast (text, type = 'success') {
        this.clearToastTimer()
        this.toast = {visible: true, text, type}
        this.toastTimer = setTimeout(() => {
          this.toast.visible = false
          this.toastTimer = null
        }, 2400)
      },
      onGlobalKeydown (e) {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
          e.preventDefault()
          this.saveDraft()
        }
      },
      closeTagMenu () {
        this.tagMenuOpen = false
      },
      isTagSelected (tag) {
        return (this.form.tags || []).indexOf(tag) !== -1
      },
      syncCategoryFromTags () {
        this.form.category = (this.form.tags && this.form.tags[0]) || '公告'
      },
      toggleTag (tag) {
        const tags = this.form.tags || []
        const idx = tags.indexOf(tag)
        if (idx === -1) {
          if (tags.length >= 10) {
            this.showToast('最多选择 10 个标签', 'error')
            return
          }
          tags.push(tag)
        } else {
          tags.splice(idx, 1)
        }
        this.syncCategoryFromTags()
      },
      removeTag (tag) {
        const tags = this.form.tags || []
        const idx = tags.indexOf(tag)
        if (idx !== -1) tags.splice(idx, 1)
        this.syncCategoryFromTags()
      },
      loadCategories () {
        api.getArticleCategories().then(res => {
          const list = (res.data.data || []).map(item => item.name).filter(Boolean)
          if (list.length) {
            this.categories = list
            if (!this.isEditMode && !this.form.tags.length) {
              this.form.tags = [list[0]]
              this.syncCategoryFromTags()
            }
          }
        }, () => {})
      },
      loadArticle () {
        if (!this.user.username || this.articleLoadStarted) return
        this.articleLoadStarted = true
        api.getArticle(this.editArticleId).then(res => {
          const data = res.data.data || {}
          if (!this.user.username || (data.created_by !== this.user.username && !this.isAdminRole)) {
            this.$Message.error('只能编辑自己的笔记')
            this.$router.replace({name: 'article-list'})
            return
          }
          this.form.title = data.title || ''
          this.form.tags = Array.isArray(data.tags) && data.tags.length
            ? data.tags.slice()
            : [data.category || this.form.category || '公告']
          this.syncCategoryFromTags()
          this.form.content = data.content || ''
          this.form.pinned = !!data.pinned
          this.form.visible = data.visible !== false
          const restored = this.loadDraft()
          if (!restored) {
            this.trackUploadsFromContent(this.form.content)
          }
          this.$nextTick(() => this.updateCursor())
        }, () => {
          this.articleLoadStarted = false
          this.$Message.error('文章不存在或无权编辑')
          this.$router.replace({name: 'article-list'})
        })
      },
      loadDraft () {
        let restored = false
        try {
          const raw = localStorage.getItem(this.draftKey)
          if (!raw) return false
          const draft = JSON.parse(raw)
          if (!draft) return false
          this.form.title = draft.title || ''
          if (Array.isArray(draft.tags) && draft.tags.length) {
            this.form.tags = draft.tags.slice()
          } else {
            this.form.tags = [draft.category || this.form.category || '公告']
          }
          this.syncCategoryFromTags()
          this.form.content = draft.content || ''
          this.form.pinned = !!draft.pinned
          if (draft.visible !== undefined) {
            this.form.visible = !!draft.visible
            this.visibilityTouched = true
          }
          this.trackUploadsFromContent(this.form.content)
          this.savedAt = draft.savedAt ? new Date(draft.savedAt).toLocaleString() : ''
          restored = true
          if (draft.savedAt) this.showToast('已恢复上次保存的本地草稿', 'info')
        } catch (e) {
          // ignore broken local draft
        }
        this.$nextTick(() => this.updateCursor())
        return restored
      },
      saveDraft () {
        const data = {
          title: this.form.title,
          category: this.form.category,
          tags: (this.form.tags || []).slice(),
          content: this.form.content,
          pinned: !!this.form.pinned,
          visible: !!this.form.visible,
          savedAt: Date.now()
        }
        try {
          localStorage.setItem(this.draftKey, JSON.stringify(data))
          this.savedAt = new Date(data.savedAt).toLocaleString()
          this.showToast('草稿已保存到本地（按 Ctrl+S 也可保存）', 'success')
        } catch (e) {
          this.showToast('保存草稿失败：浏览器本地存储不可用', 'error')
        }
      },
      clearDraft () {
        try {
          localStorage.removeItem(this.draftKey)
        } catch (e) {
          // ignore
        }
        this.savedAt = ''
      },
      showHistory () {
        if (this.savedAt) {
          this.showToast('本地草稿最近保存时间：' + this.savedAt, 'info')
        } else {
          this.showToast('暂无本地历史草稿，可先点击「保存草稿」', 'info')
        }
      },
      handleMoreMenu (name) {
        if (name === 'importMd') {
          this.$refs.mdInput && this.$refs.mdInput.click()
        } else if (name === 'exportMd') {
          const a = document.createElement('a')
          const blob = new Blob([this.form.content || ''], {type: 'text/markdown;charset=utf-8'})
          a.href = URL.createObjectURL(blob)
          a.download = ((this.form.title || '文章').trim() || '文章') + '.md'
          document.body.appendChild(a)
          a.click()
          document.body.removeChild(a)
          URL.revokeObjectURL(a.href)
          this.showToast('已导出 Markdown 文件', 'success')
        } else if (name === 'clear') {
          if (window.confirm('确定清空当前编辑的文章内容吗？')) {
            this.form.content = ''
            if (this.richMode && this.$refs.richEditor) this.$refs.richEditor.innerHTML = ''
            this.updateCursor()
            this.scheduleUploadCleanup()
            this.showToast('内容已清空', 'info')
          }
        }
      },
      handleImportFile (e) {
        const file = e.target.files && e.target.files[0]
        if (!file) return
        const reader = new FileReader()
        reader.onload = () => {
          this.form.content = String(reader.result || '')
            .replace(/^\uFEFF/, '')
            .replace(/\r\n?/g, '\n')
          this.updateCursor()
          this.scheduleUploadCleanup()
          this.showToast('已导入 Markdown 文件', 'success')
        }
        reader.readAsText(file, 'utf-8')
        e.target.value = ''
      },
      goBack () {
        const hasContent = (this.form.title || '').trim() || (this.form.content || '').trim()
        if (hasContent && !window.confirm('当前内容尚未发布，确定返回文章列表吗？')) return
        this.$router.push({name: 'article-list'})
      },
      switchMode (mode) {
        if (this.richMode) this.exitRichMode()
        this.mode = mode
        this.$nextTick(() => this.updateCursor())
      },
      toggleExpand () {
        this.expanded = !this.expanded
        if (!this.richMode) this.mode = this.expanded ? 'edit' : 'compare'
      },
      updateCursor () {
        const el = this.$refs.editor
        if (!el || this.richMode) return
        const pos = el.selectionStart || 0
        const before = (this.form.content || '').slice(0, pos)
        const parts = before.split('\n')
        this.cursor = {line: parts.length, col: parts[parts.length - 1].length}
      },
      onContentInput () {
        this.updateCursor()
        this.scheduleUploadCleanup()
      },
      trackUploadsFromContent (content) {
        const matches = (content || '').match(/\/public\/upload\/[0-9A-Za-z_-]+\.(?:png|jpg|jpeg|gif|bmp|webp)/gi) || []
        matches.forEach(path => {
          if (this.trackedUploads.indexOf(path) === -1) this.trackedUploads.push(path)
        })
      },
      scheduleUploadCleanup () {
        if (this.cleanupTimer) clearTimeout(this.cleanupTimer)
        this.cleanupTimer = setTimeout(() => {
          this.cleanupTimer = null
          this.cleanupRemovedUploads()
        }, 250)
      },
      cleanupRemovedUploads () {
        if (!this.trackedUploads.length) return
        const content = this.form.content || ''
        const removed = this.trackedUploads.filter(path => content.indexOf(path) === -1)
        if (!removed.length) return
        this.trackedUploads = this.trackedUploads.filter(path => content.indexOf(path) !== -1)
        removed.forEach(path => this.deleteUploadedImage(path))
      },
      deleteUploadedImage (filePath) {
        const cookieMatch = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)
        const csrfToken = cookieMatch ? decodeURIComponent(cookieMatch[1]) : ''
        fetch('/api/article/upload_image/delete', {
          method: 'POST',
          credentials: 'same-origin',
          headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrfToken},
          body: JSON.stringify({file_path: filePath, article_id: this.editArticleId || null})
        }).then(res => res.json().catch(() => ({}))).then(result => {
          if (!result || result.error) {
            if (this.form.content.indexOf(filePath) === -1 && this.trackedUploads.indexOf(filePath) === -1) {
              this.trackedUploads.push(filePath)
            }
            const msg = result && typeof result.data === 'string' ? result.data : '未知错误'
            this.showToast('服务器图片删除失败：' + msg, 'error')
          } else {
            const data = result.data || {}
            if (data.kept) {
              this.showToast(data.msg || '图片仍被其他内容使用，已保留', 'info')
            } else {
              this.showToast('已从正文删除图片，并同步删除服务器文件', 'info')
            }
          }
        }).catch(() => {
          this.showToast('服务器图片删除失败，请稍后重试', 'error')
        })
      },
      insertTab () {
        if (this.richMode) {
          document.execCommand('insertText', false, '  ')
          this.syncRichContent()
        } else {
          this.insertText('  ')
        }
      },
      insertText (text) {
        const el = this.$refs.editor
        if (!el) {
          this.form.content += text
          return
        }
        const value = this.form.content || ''
        const start = el.selectionStart
        const end = el.selectionEnd
        this.form.content = value.slice(0, start) + text + value.slice(end)
        this.scheduleUploadCleanup()
        const pos = start + text.length
        this.$nextTick(() => {
          if (this.$refs.editor) {
            this.$refs.editor.focus()
            this.$refs.editor.setSelectionRange(pos, pos)
            this.updateCursor()
          }
        })
      },
      wrapSelection (before, after, placeholder) {
        const el = this.$refs.editor
        const value = this.form.content || ''
        const start = el ? el.selectionStart : value.length
        const end = el ? el.selectionEnd : value.length
        const selected = value.slice(start, end)
        const inner = selected || placeholder
        const replacement = before + inner + after
        this.form.content = value.slice(0, start) + replacement + value.slice(end)
        this.scheduleUploadCleanup()
        const selStart = start + before.length
        const selEnd = selStart + inner.length
        this.$nextTick(() => {
          if (this.$refs.editor) {
            this.$refs.editor.focus()
            this.$refs.editor.setSelectionRange(selStart, selEnd)
            this.updateCursor()
          }
        })
      },
      prefixLines (prefix, placeholder) {
        const el = this.$refs.editor
        const value = this.form.content || ''
        const start = el ? el.selectionStart : value.length
        const end = el ? el.selectionEnd : value.length
        const lineStart = value.lastIndexOf('\n', start - 1) + 1
        let lineEnd = value.indexOf('\n', end)
        if (lineEnd === -1) lineEnd = value.length
        const block = value.slice(lineStart, lineEnd) || placeholder
        const replacement = block.split('\n').map(line => prefix + line).join('\n')
        this.form.content = value.slice(0, lineStart) + replacement + value.slice(lineEnd)
        this.scheduleUploadCleanup()
        const pos = lineStart + replacement.length
        this.$nextTick(() => {
          if (this.$refs.editor) {
            this.$refs.editor.focus()
            this.$refs.editor.setSelectionRange(pos, pos)
            this.updateCursor()
          }
        })
      },
      insertMarkdownBlock (template, placeholder) {
        const el = this.$refs.editor
        if (!el) return
        const value = this.form.content || ''
        const start = el.selectionStart
        const end = el.selectionEnd
        const selected = value.slice(start, end)
        const hasPlaceholder = placeholder !== null && placeholder !== undefined
        const body = hasPlaceholder ? (selected || placeholder) : ''
        const block = hasPlaceholder ? template.replace('@@BODY@@', body) : template
        const before = value.slice(0, start)
        const after = value.slice(end)
        let leading = ''
        if (before && !/\n$/.test(before)) leading = '\n\n'
        else if (before && !/\n\n$/.test(before)) leading = '\n'
        let trailing = ''
        if (after && !/^\n/.test(after)) trailing = '\n\n'
        else if (after && !/^\n\n/.test(after)) trailing = '\n'
        this.form.content = before + leading + block + trailing + after
        this.scheduleUploadCleanup()
        let selStart
        let selEnd
        if (hasPlaceholder) {
          const bodyOffset = leading.length + template.indexOf('@@BODY@@')
          selStart = start + bodyOffset
          selEnd = selStart + body.length
        } else {
          selStart = start + leading.length + block.length
          selEnd = selStart
        }
        this.$nextTick(() => {
          if (this.$refs.editor) {
            this.$refs.editor.focus()
            this.$refs.editor.setSelectionRange(selStart, selEnd)
            this.updateCursor()
          }
        })
      },
      applyBold () {
        if (this.richMode) return this.execRich('bold')
        this.wrapSelection('**', '**', '粗体文字')
      },
      applyItalic () {
        if (this.richMode) return this.execRich('italic')
        this.wrapSelection('*', '*', '斜体文字')
      },
      handleHeading (name) {
        const level = name === 'p' ? 0 : Number(String(name).slice(1))
        this.applyHeadingLevel(level)
      },
      applyHeadingLevel (level) {
        if (this.richMode) {
          return this.execRich('formatBlock', level > 0 ? '<h' + level + '>' : '<p>')
        }
        const el = this.$refs.editor
        if (!el) return
        const value = this.form.content || ''
        const start = el.selectionStart
        const end = el.selectionEnd
        const lineStart = value.lastIndexOf('\n', start - 1) + 1
        let lineEnd = value.indexOf('\n', end)
        if (lineEnd === -1) lineEnd = value.length
        const block = value.slice(lineStart, lineEnd)
        let newBlock
        if (!block.trim()) {
          if (level === 0) return
          newBlock = '#'.repeat(level) + ' 标题'
        } else {
          newBlock = block.split('\n').map((line) => {
            if (!line.trim() || /^( {4}|\t)/.test(line)) return line
            const heading = line.match(/^\s{0,3}#{1,6}\s+(.*)$/)
            const text = heading ? heading[1] : line
            if (level === 0) return text
            return '#'.repeat(level) + ' ' + text.replace(/^\s{0,3}/, '')
          }).join('\n')
        }
        this.form.content = value.slice(0, lineStart) + newBlock + value.slice(lineEnd)
        this.scheduleUploadCleanup()
        const pos = lineStart + newBlock.length
        this.$nextTick(() => {
          if (this.$refs.editor) {
            this.$refs.editor.focus()
            this.$refs.editor.setSelectionRange(pos, pos)
            this.updateCursor()
          }
        })
      },
      applyUnderline () {
        if (this.richMode) return this.execRich('underline')
        this.wrapSelection('<u>', '</u>', '下划线文字')
      },
      applyInlineCode () {
        if (this.richMode) {
          const selection = window.getSelection ? window.getSelection().toString() : ''
          return this.execRich('insertHTML', '<code>' + escapeHtml(selection || '代码') + '</code>')
        }
        this.wrapSelection('`', '`', '代码')
      },
      applyHighlight () {
        if (this.richMode) return this.execRich('hiliteColor', '#fff3a3')
        this.wrapSelection('<mark>', '</mark>', '高亮文字')
      },
      applySubscript () {
        if (this.richMode) return this.execRich('subscript')
        this.wrapSelection('<sub>', '</sub>', '下标')
      },
      applySuperscript () {
        if (this.richMode) return this.execRich('superscript')
        this.wrapSelection('<sup>', '</sup>', '上标')
      },
      applyStrike () {
        if (this.richMode) return this.execRich('strikeThrough')
        this.wrapSelection('~~', '~~', '删除线文字')
      },
      handleList (name) {
        if (this.richMode) {
          if (name === 'ol') return this.execRich('insertOrderedList')
          if (name === 'ul') return this.execRich('insertUnorderedList')
          return this.execRich('insertHTML', '<ul><li>待办事项</li></ul>')
        }
        if (name === 'ol') this.prefixLines('1. ', '列表项')
        else if (name === 'task') this.prefixLines('- [ ] ', '待办事项')
        else this.prefixLines('- ', '列表项')
      },
      codePlaceholder (language) {
        const lang = String(language || '').toLowerCase()
        if (['python', 'bash', 'shell', 'ruby', 'r', 'yaml', 'dockerfile', 'makefile'].indexOf(lang) !== -1) return '# 在这里写代码'
        if (lang === 'sql') return '-- 在这里写代码'
        if (['html', 'xml'].indexOf(lang) !== -1) return '<!-- 在这里写代码 -->'
        if (lang === 'css') return '/* 在这里写代码 */'
        if (lang === 'json') return '{"key": "value"}'
        if (lang === 'markdown') return '# 标题'
        if (!lang || lang === 'text') return '在这里写代码'
        return '// 在这里写代码'
      },
      insertCodeBlock (language) {
        const lang = String(language || '')
        const fenceLang = lang === 'auto' ? '' : lang
        const placeholder = lang === 'auto' ? '// 在这里写代码' : this.codePlaceholder(lang)
        if (this.richMode) {
          const richClass = lang && lang !== 'auto' ? ' class="lang-' + lang + '"' : ''
          return this.execRich('insertHTML', '<pre><code' + richClass + '>' + escapeHtml(placeholder) + '</code></pre><p><br></p>')
        }
        this.insertMarkdownBlock('```' + fenceLang + '\n@@BODY@@\n```', placeholder)
      },
      handleCodeMenu (name) {
        if (name === 'inline') {
          return this.applyInlineCode()
        }
        let lang = ''
        if (name.indexOf('block-') === 0) {
          lang = name.slice(6)
          if (lang === 'more') {
            const custom = window.prompt('请输入代码语言标识（例如 kotlin、typescript、rust）', '')
            if (!custom) return
            lang = String(custom).trim().toLowerCase()
            if (!/^[a-z0-9_+#.-]+$/.test(lang)) {
              this.showToast('语言标识只能包含字母、数字及 + # _ . -', 'error')
              return
            }
          }
        } else if (name === 'block') {
          lang = 'auto'
        }
        this.insertCodeBlock(lang)
      },
      handleFormatMenu (name) {
        if (this.richMode) {
          if (name === 'quote') return this.execRich('formatBlock', '<blockquote>')
          if (name === 'divider') return this.execRich('insertHorizontalRule')
          if (name === 'table') return this.execRich('insertHTML', '<table border="1" cellpadding="6" cellspacing="0"><tbody><tr><th>列1</th><th>列2</th><th>列3</th></tr><tr><td>内容</td><td>内容</td><td>内容</td></tr></tbody></table><p><br></p>')
          return
        }
        if (name === 'quote') {
          this.prefixLines('> ', '引用内容')
        } else if (name === 'divider') {
          this.insertMarkdownBlock('---', null)
        } else if (name === 'table') {
          this.insertMarkdownBlock('| 列1 | 列2 | 列3 |\n| --- | --- | --- |\n| 内容 | 内容 | 内容 |', null)
        }
      },
      handleMoreFormat (name) {
        if (name === 'highlight') return this.applyHighlight()
        if (name === 'subscript') return this.applySubscript()
        if (name === 'superscript') return this.applySuperscript()
      },
      insertLink () {
        const url = window.prompt('请输入链接地址', 'https://')
        if (!url) return
        if (this.richMode) return this.execRich('createLink', url)
        const el = this.$refs.editor
        const selected = el ? (this.form.content || '').slice(el.selectionStart, el.selectionEnd) : ''
        this.insertText('[' + (selected || '链接文字') + '](' + url + ')')
      },
      chooseImage () {
        if (this.uploadingImage) return
        this.$refs.imageInput && this.$refs.imageInput.click()
      },
      handleImageFile (e) {
        const file = e.target.files && e.target.files[0]
        if (!file) return
        const formData = new FormData()
        formData.append('image', file)
        if (this.editArticleId) formData.append('article_id', this.editArticleId)
        this.uploadingImage = true
        const cookieMatch = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)
        const csrfToken = cookieMatch ? decodeURIComponent(cookieMatch[1]) : ''
        fetch('/api/article/upload_image', {
          method: 'POST',
          body: formData,
          credentials: 'same-origin',
          headers: {'X-CSRFToken': csrfToken}
        })
          .then(res => res.json().catch(() => ({})).then(body => ({ok: res.ok, body})))
          .then(({ok, body}) => {
            this.uploadingImage = false
            const data = body && body.data
            if (ok && data && data.file_path) {
              const alt = (file.name || '图片').replace(/\.[^.]+$/, '')
              if (this.trackedUploads.indexOf(data.file_path) === -1) {
                this.trackedUploads.push(data.file_path)
              }
              if (this.richMode && this.$refs.richEditor) {
                this.$refs.richEditor.focus()
                document.execCommand('insertHTML', false, '<img src="' + data.file_path + '" alt="' + alt + '" style="max-width:100%">')
                this.syncRichContent()
              } else {
                this.insertText('![' + alt + '](' + data.file_path + ')')
              }
              this.showToast('图片上传成功', 'success')
            } else {
              const msg = (body && typeof body.data === 'string' && body.data) ||
                (data && data.msg) || (body && body.msg) || '图片上传失败'
              this.showToast(msg, 'error')
            }
          })
          .catch(() => {
            this.uploadingImage = false
            this.showToast('图片上传失败，请稍后重试', 'error')
          })
        e.target.value = ''
      },
      syncRichContent () {
        if (!this.richMode) return
        const el = this.$refs.richEditor
        if (el) {
          this.form.content = el.innerHTML || ''
          this.scheduleUploadCleanup()
        }
      },
      execRich (command, value) {
        const el = this.$refs.richEditor
        if (!el) return
        el.focus()
        try {
          document.execCommand(command, false, value)
        } catch (e) {
          // ignore unsupported commands
        }
        this.syncRichContent()
      },
      toggleRichMode () {
        if (!this.richMode) {
          this.richMode = true
          this.$nextTick(() => {
            const el = this.$refs.richEditor
            if (!el) return
            const content = this.form.content || ''
            el.innerHTML = /^\s*</.test(content) ? content : renderMarkdown(content)
            this.form.content = el.innerHTML
          })
        } else {
          this.exitRichMode()
        }
      },
      exitRichMode () {
        if (!this.richMode) return
        this.syncRichContent()
        this.form.content = this.htmlToMarkdown(this.form.content || '')
        this.richMode = false
        this.scheduleUploadCleanup()
        this.$nextTick(() => this.updateCursor())
      },
      htmlToMarkdown (html) {
        const walk = (node) => {
          if (node.nodeType === 3) return node.nodeValue
          if (node.nodeType !== 1) return ''
          const tag = node.tagName.toLowerCase()
          const children = () => Array.from(node.childNodes).map(walk).join('')
          switch (tag) {
            case 'br': return '\n'
            case 'p':
            case 'div': return children() + '\n\n'
            case 'h1': return '# ' + children() + '\n\n'
            case 'h2': return '## ' + children() + '\n\n'
            case 'h3': return '### ' + children() + '\n\n'
            case 'h4': return '#### ' + children() + '\n\n'
            case 'h5': return '##### ' + children() + '\n\n'
            case 'h6': return '###### ' + children() + '\n\n'
            case 'strong':
            case 'b': return '**' + children() + '**'
            case 'em':
            case 'i': return '*' + children() + '*'
            case 's':
            case 'del':
            case 'strike': return '~~' + children() + '~~'
            case 'code': return '`' + (node.textContent || '') + '`'
            case 'pre': return '```\n' + (node.textContent || '') + '\n```\n\n'
            case 'blockquote': return children().split('\n').filter(Boolean).map(line => '> ' + line).join('\n') + '\n\n'
            case 'ul': return Array.from(node.children).map(li => '- ' + walk(li)).join('\n') + '\n\n'
            case 'ol': return Array.from(node.children).map((li, i) => (i + 1) + '. ' + walk(li)).join('\n') + '\n\n'
            case 'li': return children()
            case 'a': return '[' + children() + '](' + (node.getAttribute('href') || '') + ')'
            case 'img': return '![' + (node.getAttribute('alt') || '') + '](' + (node.getAttribute('src') || '') + ')'
            case 'hr': return '\n---\n\n'
            case 'table': {
              const rows = Array.from(node.querySelectorAll('tr'))
              if (!rows.length) return ''
              const cells = rows.map(tr => Array.from(tr.children).map(td => (td.textContent || '').trim()))
              const lines = ['| ' + cells[0].join(' | ') + ' |', '| ' + cells[0].map(() => '---').join(' | ') + ' |']
              cells.slice(1).forEach(row => lines.push('| ' + row.join(' | ') + ' |'))
              return lines.join('\n') + '\n\n'
            }
            default: return children()
          }
        }
        const doc = new DOMParser().parseFromString('<div>' + html + '</div>', 'text/html')
        return walk(doc.body.firstElementChild || doc.body).replace(/\n{3,}/g, '\n\n').trim()
      },
      scrollToHeading (index) {
        if (this.richMode) return
        if (this.mode === 'edit') this.mode = 'compare'
        this.$nextTick(() => {
          const pane = this.$refs.preview
          if (!pane) return
          const headings = pane.querySelectorAll('.preview-content h1, .preview-content h2, .preview-content h3, .preview-content h4, .preview-content h5, .preview-content h6')
          if (headings[index]) headings[index].scrollIntoView({behavior: 'smooth', block: 'start'})
        })
      },
      publish () {
        if (this.publishing) return
        const title = (this.form.title || '').trim()
        if (title.length < 5 || title.length > 100) {
          this.showToast('请输入 5~100 个字的文章标题', 'error')
          return
        }
        if (!(this.form.content || '').trim()) {
          this.showToast('请输入文章内容', 'error')
          return
        }
        if (!this.form.tags || !this.form.tags.length) {
          this.showToast('请至少选择一个标签', 'error')
          return
        }
        if (this.richMode) this.syncRichContent()
        this.publishing = true
        const payload = {
          title,
          category: (this.form.tags && this.form.tags[0]) || this.form.category || (this.categories[0] || '公告'),
          tags: (this.form.tags || []).slice(),
          content: this.form.content,
          pinned: !!this.form.pinned
        }
        if (!this.isEditMode || this.isAdminRole) {
          payload.visible = !!this.form.visible
        }
        const request = this.isEditMode
          ? api.updateOwnArticle(Object.assign({id: this.editArticleId}, payload))
          : api.createArticle(payload)
        request.then(res => {
          this.publishing = false
          const data = res.data.data || {}
          this.clearDraft()
          if (this.isEditMode) {
            this.$success('修改已保存')
            this.$router.push({name: 'article-detail', params: {articleID: this.editArticleId}})
          } else if (data.visible === false) {
            if (data.public_request_status === 'pending') {
              this.$info('笔记已发布，公开申请已提交，请等待管理员审核')
            } else if (this.isAdminRole) {
              this.$success('文章已发布（仅自己可见）')
            } else {
              this.$info('笔记已发布，仅自己可见；之后可在「我的文章」申请公开')
            }
            this.$router.push({name: 'article-list', query: {filter: 'my'}})
          } else {
            this.$success('文章已发布')
            this.$router.push({name: 'article-list'})
          }
        }, () => {
          this.publishing = false
        })
      }
    }
  }
</script>

<style scoped lang="less">
  .article-editor-page {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 1500;
    display: flex;
    flex-direction: column;
    background: #f5f6f7;
    color: #222226;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Arial, sans-serif;
  }
  .hidden-file {
    display: none;
  }
  .editor-header {
    flex: none;
    position: relative;
    height: 72px;
    display: flex;
    align-items: center;
    padding: 0 22px;
    background: #fff;
    border-bottom: 1px solid #e8e9eb;
    box-shadow: 0 2px 8px rgba(16, 24, 40, 0.04);
    z-index: 10;
  }
  .brand {
    flex: none;
    font-size: 20px;
    font-weight: 400;
    color: #000;
    letter-spacing: normal;
    cursor: pointer;
    margin-right: 22px;
  }
  .back-btn {
    flex: none;
    height: 38px;
    padding: 0 15px;
    border-radius: 6px;
    border: 1px solid #e4e6ea;
    background: #fff;
    color: #333;
    font-size: 15px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    &:hover {
      background: #f7f8fa;
    }
    .back-arrow {
      font-size: 22px;
      line-height: 1;
      margin-top: -2px;
    }
  }
  .title-wrap {
    flex: 1 1 auto;
    min-width: 0;
    display: flex;
    align-items: center;
    margin: 0 24px;
  }
  .title-input {
    flex: 1 1 auto;
    min-width: 0;
    height: 46px;
    border: none;
    outline: none;
    background: transparent;
    font-size: 22px;
    font-weight: 500;
    color: #1f2329;
    &::placeholder {
      color: #8a8f99;
      font-weight: 400;
    }
  }
  .title-count {
    flex: none;
    margin-left: 12px;
    color: #8a8f99;
    font-size: 13px;
    white-space: nowrap;
  }
  .header-right {
    flex: none;
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .header-field {
    color: #8a8f99;
    font-size: 13px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .tag-field {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    flex: none;
  }
  .tag-field-label {
    color: #8a8f99;
    font-size: 13px;
    white-space: nowrap;
  }
  .tag-select-box {
    min-width: 130px;
    max-width: 240px;
    height: 32px;
    padding: 0 24px 0 6px;
    border: 1px solid #e4e6ea;
    border-radius: 5px;
    background: #fff;
    display: flex;
    align-items: center;
    gap: 4px;
    overflow-x: auto;
    overflow-y: hidden;
    white-space: nowrap;
    cursor: pointer;
    position: relative;
    box-sizing: border-box;
    scrollbar-width: none;
    &::-webkit-scrollbar {
      display: none;
    }
  }
  .selected-tag {
    display: inline-flex;
    align-items: center;
    height: 22px;
    padding: 0 4px 0 7px;
    border-radius: 11px;
    background: #f0f7ff;
    color: #2d8cf0;
    border: 1px solid #cfe6ff;
    font-size: 12px;
    flex: none;
  }
  .tag-remove {
    margin-left: 3px;
    width: 14px;
    height: 14px;
    line-height: 14px;
    text-align: center;
    border-radius: 50%;
    cursor: pointer;
    color: #7fb5f5;
    &:hover {
      background: #d6eaff;
      color: #1264c4;
    }
  }
  .tag-placeholder {
    color: #aab2bf;
    font-size: 13px;
  }
  .tag-caret {
    position: absolute;
    right: 8px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 13px;
    color: #86909c;
    pointer-events: none;
  }
  .tag-dropdown {
    position: absolute;
    top: 38px;
    right: 0;
    z-index: 2000;
    min-width: 210px;
    max-width: 260px;
    max-height: 320px;
    overflow-y: auto;
    padding: 6px 0;
    border: 1px solid #e4e6ea;
    border-radius: 8px;
    background: #fff;
    box-shadow: 0 8px 24px rgba(16, 24, 40, 0.16);
  }
  .tag-option {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px;
    margin: 0;
    font-size: 14px;
    color: #4e5969;
    font-weight: 400;
    cursor: pointer;
    white-space: nowrap;
    &:hover {
      background: #f5f8ff;
    }
    &.checked {
      color: #2d8cf0;
      font-weight: 600;
    }
    input {
      accent-color: #2d8cf0;
    }
  }
  .tag-empty {
    padding: 14px;
    color: #a0a7b3;
    font-size: 12px;
    text-align: center;
  }
  .tag-dropdown-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px 4px;
    border-top: 1px solid #f0f1f3;
    margin-top: 4px;
    color: #86909c;
    font-size: 12px;
    button {
      border: none;
      background: #2d8cf0;
      color: #fff;
      border-radius: 4px;
      padding: 4px 10px;
      font-size: 12px;
      cursor: pointer;
    }
  }
  .visibility-field {
    color: #8a8f99;
    font-size: 13px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    white-space: nowrap;
  }
  .native-select {
    height: 32px;
    border: 1px solid #e4e6ea;
    border-radius: 5px;
    background: #fff;
    color: #333;
    padding: 0 6px;
    outline: none;
    font-size: 13px;
  }
  .pin-toggle {
    color: #8a8f99;
    font-size: 13px;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    input {
      accent-color: #fc5531;
    }
  }
  .avatar {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    overflow: hidden;
    background: #e8f7ff;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #2d8cf0;
    font-weight: 600;
    flex: none;
    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }
  .editor-workspace {
    flex: 1 1 auto;
    min-height: 0;
    position: relative;
    display: flex;
    align-items: stretch;
    padding: 14px 70px 12px 18px;
  }
  .editor-card {
    flex: 1 1 auto;
    min-width: 0;
    min-height: 0;
    background: #fff;
    border-radius: 6px;
    display: flex;
    flex-direction: column;
    overflow: visible;
    box-shadow: 0 1px 4px rgba(16, 24, 40, 0.04);
    position: relative;
  }
  .editor-topbar {
    flex: none;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 20px 8px;
  }
  .mode-tabs {
    display: inline-flex;
    align-items: center;
    gap: 2px;
    padding: 3px;
    border-radius: 7px;
    background: #f2f3f5;
    button {
      height: 34px;
      padding: 0 16px;
      border: none;
      border-radius: 6px;
      background: transparent;
      color: #4e5969;
      font-size: 15px;
      font-weight: 500;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      &.active {
        background: #1f2329;
        color: #fff;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18);
      }
      &:hover:not(.active) {
        color: #1f2329;
      }
    }
  }
  .tab-icon {
    font-size: 14px;
    font-weight: 700;
    opacity: 0.9;
  }
  .rich-toggle {
    height: 34px;
    padding: 0 15px;
    border: 1px solid #e4e6ea;
    border-radius: 6px;
    background: #fff;
    color: #4e5969;
    font-size: 13px;
    cursor: pointer;
    &:hover,
    &.active {
      color: #fc5531;
      border-color: #fc5531;
    }
  }
  .format-toolbar {
    flex: none;
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 2px;
    padding: 2px 16px 10px;
    border-bottom: 1px solid #eef0f2;
    position: relative;
    z-index: 5;
  }
  .fmt-btn {
    height: 34px;
    padding: 0 9px;
    border: none;
    border-radius: 5px;
    background: transparent;
    color: #4e5969;
    font-size: 14px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    white-space: nowrap;
    &:hover {
      background: #f2f3f5;
      color: #1f2329;
    }
    &:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }
  }
  .fmt-letter {
    font-weight: 700;
    font-size: 17px;
    padding: 0 10px;
  }
    .fmt-bold { font-family: Georgia, serif; }
    .fmt-italic { font-family: Georgia, serif; font-style: italic; }
    .fmt-underline { font-family: Georgia, serif; text-decoration: underline; }
    .fmt-strike { text-decoration: line-through; }
    .fmt-code {
      font-family: Consolas, Monaco, 'Courier New', monospace;
      font-size: 14px;
      padding: 0 7px;
    }
  .fmt-icon {
    font-size: 21px;
    padding: 0 8px;
  }
  .fmt-divider {
    width: 1px;
    height: 20px;
    background: #e5e6eb;
    margin: 0 7px;
  }
  .caret {
    font-size: 13px;
    color: #86909c;
    margin-left: 2px;
  }
  .fmt-dropdown {
    margin-right: 0;
  }
  .editor-body {
    flex: 1 1 auto;
    min-height: 0;
    display: flex;
    align-items: stretch;
    background: #fff;
    border-bottom: 1px solid #eef0f2;
    overflow: hidden;
  }
  .source-pane,
  .preview-pane,
  .rich-pane {
    min-width: 0;
    min-height: 0;
  }
  .source-pane {
    width: 50%;
    display: flex;
    border-right: 1px solid #eef0f2;
  }
  .editor-body.edit .source-pane {
    width: 100%;
    border-right: none;
  }
  .editor-body.preview .preview-pane {
    width: 100%;
  }
  .md-textarea {
    flex: 1 1 auto;
    width: 100%;
    height: 100%;
    resize: none;
    border: none;
    outline: none;
    padding: 26px 28px;
    box-sizing: border-box;
    font-family: "JetBrains Mono", Consolas, Monaco, "Courier New", monospace;
    font-size: 15px;
    line-height: 1.8;
    color: #2b2d33;
    background: transparent;
    overflow: auto;
    &::placeholder {
      color: #aab2bf;
    }
  }
  .preview-pane {
    width: 50%;
    padding: 26px 34px;
    box-sizing: border-box;
    overflow: auto;
    background: #fff;
  }
  .preview-content {
    font-size: 16px;
    line-height: 1.85;
    color: #2b2d33;
    word-break: break-word;
    /deep/ h1,
    /deep/ h2,
    /deep/ h3,
    /deep/ h4 {
      margin: 0.8em 0 0.5em;
      font-weight: 700;
      line-height: 1.4;
      color: #1f2329;
    }
    /deep/ h1 { font-size: 28px; border-bottom: 1px solid #eef0f2; padding-bottom: 12px; }
    /deep/ h2 { font-size: 23px; }
    /deep/ h3 { font-size: 19px; }
    /deep/ p { margin: 0.65em 0; }
    /deep/ a { color: #2d8cf0; }
    /deep/ code {
      padding: 2px 5px;
      border-radius: 3px;
      background: #f3f4f6;
      color: #d63384;
      font-family: Consolas, Monaco, monospace;
      font-size: 0.92em;
    }
    /deep/ pre {
      padding: 14px 16px;
      background: #f6f8fa;
      border-radius: 6px;
      overflow: auto;
      line-height: 1.7;
      code {
        background: transparent;
        color: #24292f;
        padding: 0;
      }
    }
    /deep/ blockquote {
      margin: 0.8em 0;
      padding: 6px 14px;
      border-left: 4px solid #d0d7de;
      background: #f8fafc;
      color: #57606a;
    }
    /deep/ ul,
    /deep/ ol {
      padding-left: 1.6em;
      margin: 0.5em 0;
    }
    /deep/ img {
      max-width: 100%;
      height: auto;
    }
  }
  .preview-empty {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #aab2bf;
    font-size: 15px;
    p {
      margin: 4px 0;
    }
    .preview-empty-icon {
      width: 56px;
      height: 56px;
      border-radius: 50%;
      background: #f2f3f5;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 26px;
      color: #c2c8d1;
      margin-bottom: 10px;
    }
    .preview-empty-sub {
      font-size: 12px;
      color: #c2c8d1;
    }
  }
  .rich-mode .rich-pane {
    width: 50%;
    display: flex;
    border-right: 1px solid #eef0f2;
  }
  .rich-mode .rich-preview {
    width: 50%;
  }
  .rich-editor {
    flex: 1 1 auto;
    width: 100%;
    height: 100%;
    box-sizing: border-box;
    padding: 26px 34px;
    outline: none;
    overflow: auto;
    font-size: 16px;
    line-height: 1.85;
    color: #2b2d33;
    h1, h2, h3, h4, h5, h6 {
      margin: 0.7em 0 0.4em;
    }
    p { margin: 0.6em 0; }
    pre {
      padding: 12px 14px;
      background: #f6f8fa;
      border-radius: 6px;
      overflow: auto;
    }
    blockquote {
      margin: 0.6em 0;
      padding: 4px 14px;
      border-left: 4px solid #d0d7de;
      background: #f8fafc;
    }
    img { max-width: 100%; }
    table { border-collapse: collapse; }
    td, th { padding: 6px 10px; border: 1px solid #dcdfe6; }
  }
  .editor-statusbar {
    flex: none;
    min-height: 66px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 9px 16px 9px 20px;
    box-sizing: border-box;
    background: #fff;
    border-radius: 0 0 6px 6px;
  }
  .status-info {
    min-width: 0;
    color: #86909c;
    font-size: 12px;
    line-height: 1.65;
  }
  .status-line {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
    span {
      white-space: nowrap;
    }
  }
  .status-line-second {
    margin-top: 4px;
    color: #a0a7b3;
  }
  .status-tag {
    display: inline-block;
    padding: 0 5px;
    border-radius: 3px;
    background: #f2f3f5;
    color: #86909c;
    font-size: 11px;
  }
  .saved-at {
    color: #2d8cf0;
  }
  .status-actions {
    flex: none;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .visibility-tip {
    color: #fc5531;
    font-size: 12px;
    white-space: nowrap;
  }
  .draft-btn {
    height: 40px;
    padding: 0 18px;
    border: 1px solid #e4e6ea;
    border-radius: 6px;
    background: #f7f8fa;
    color: #4e5969;
    font-size: 14px;
    cursor: pointer;
    &:hover {
      background: #fff;
      border-color: #c9cdd4;
    }
  }
  .publish-btn {
    height: 40px;
    padding: 0 22px;
    border: none;
    border-radius: 6px;
    background: #fc5531;
    color: #fff;
    font-size: 15px;
    font-weight: 500;
    cursor: pointer;
    box-shadow: 0 2px 6px rgba(252, 85, 49, 0.25);
    &:hover {
      background: #e94a27;
    }
    &:disabled {
      opacity: 0.65;
      cursor: not-allowed;
    }
  }
  .toc-panel {
    position: absolute;
    top: 112px;
    right: 12px;
    width: 220px;
    max-height: 55vh;
    overflow: auto;
    padding: 10px 0;
    background: #fff;
    border: 1px solid #e4e6ea;
    border-radius: 8px;
    box-shadow: 0 8px 24px rgba(16, 24, 40, 0.16);
    z-index: 30;
  }
  .toc-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 14px 8px;
    font-weight: 600;
    color: #1f2329;
    border-bottom: 1px solid #f0f1f3;
    button {
      border: none;
      background: transparent;
      color: #86909c;
      font-size: 18px;
      cursor: pointer;
    }
  }
  .toc-empty {
    padding: 14px;
    color: #a0a7b3;
    font-size: 12px;
    line-height: 1.6;
  }
  .toc-item {
    display: block;
    width: 100%;
    border: none;
    background: transparent;
    text-align: left;
    padding: 6px 14px;
    color: #4e5969;
    font-size: 13px;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    &:hover {
      background: #f2f7ff;
      color: #2d8cf0;
    }
  }
  .editor-rail {
    flex: none;
    width: 52px;
    margin-left: 12px;
    padding: 4px 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
  }
  .rail-btn {
    width: 46px;
    padding: 8px 0;
    border: none;
    border-radius: 8px;
    background: #fff;
    color: #86909c;
    font-size: 11px;
    line-height: 1.5;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    cursor: pointer;
    &:hover,
    &.active {
      color: #fc5531;
      background: #fff4f0;
    }
  }
  .rail-icon {
    font-size: 20px;
    line-height: 20px;
  }
  .rail-ai {
    font-size: 15px;
    font-weight: 800;
    letter-spacing: -0.5px;
  }
  .feedback-float {
    position: absolute;
    right: 12px;
    bottom: 26px;
    width: 38px;
    padding: 9px 0;
    border: 1px solid #ffd5c8;
    border-radius: 8px;
    background: #fff;
    color: #fc5531;
    font-size: 13px;
    line-height: 1.4;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(252, 85, 49, 0.12);
  }
  .editor-toast {
    position: fixed;
    top: 88px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 4000;
    max-width: 70vw;
    padding: 10px 18px;
    border-radius: 6px;
    background: #1f2329;
    color: #fff;
    font-size: 13px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18);
    &.error {
      background: #e94a27;
    }
    &.info {
      background: #2d8cf0;
    }
  }
  .toast-fade-enter-active,
  .toast-fade-leave-active {
    transition: opacity 0.2s;
  }
  .toast-fade-enter,
  .toast-fade-leave-to {
    opacity: 0;
  }

  @media (max-width: 1100px) {
    .editor-header {
      padding: 0 12px;
    }
    .brand {
      margin-right: 10px;
      font-size: 19px;
    }
    .title-wrap {
      margin: 0 12px;
    }
    .title-input {
      font-size: 18px;
    }
    .header-right {
      gap: 8px;
    }
    .header-field,
    .pin-toggle {
      display: none;
    }
    .editor-workspace {
      padding: 10px 10px 8px;
    }
    .editor-rail,
    .feedback-float {
      display: none;
    }
  }
  @media (max-width: 760px) {
    .back-btn {
      padding: 0 9px;
      font-size: 13px;
    }
    .brand {
      display: none;
    }
    .title-wrap {
      margin-left: 10px;
      margin-right: 6px;
    }
    .editor-body {
      flex-direction: column;
      overflow: auto;
    }
    .source-pane,
    .preview-pane,
    .rich-mode .rich-pane,
    .rich-mode .rich-preview {
      width: 100%;
      border-right: none;
    }
    .source-pane {
      min-height: 45vh;
    }
    .preview-pane {
      min-height: 40vh;
      border-top: 1px solid #eef0f2;
    }
    .editor-statusbar {
      flex-wrap: wrap;
      align-items: flex-start;
    }
    .status-actions {
      margin-left: auto;
    }
  }
</style>
