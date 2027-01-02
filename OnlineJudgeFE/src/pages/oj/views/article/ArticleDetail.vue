<template>
  <div class="flex-container">
    <div id="main">
      <Panel shadow>
        <div slot="title">
          <a class="back" @click="$router.back()"><Icon type="ios-arrow-back"></Icon> 返回</a>
          <span class="title">{{ article.title }}</span>
        </div>
        <div class="article-meta">
          <Tag v-for="tag in articleTags" :key="tag" color="blue">{{ tag }}</Tag>
          <span>{{ article.created_by }}<user-title :username="article.created_by"></user-title></span>
          <span>{{ article.create_time }}</span>
        </div>

        <div v-if="isOwnArticle && article.visible === false" class="private-notice">
          <Icon type="ios-lock-outline"></Icon>
          <span v-if="isAdminRole">该笔记仅自己可见，可在后台「文章管理」中修改公开状态。</span>
          <span v-else-if="article.public_request_status === 'pending'">该笔记仅自己可见，公开申请正在审核中，请耐心等待管理员审核。</span>
          <span v-else-if="article.public_request_status === 'rejected'">该笔记仅自己可见，上次公开申请未通过，可重新申请。</span>
          <span v-else>该笔记仅自己可见，尚未公开。</span>
          <div v-if="!isAdminRole && article.public_request_status === 'rejected'" class="reject-reason">
            <b>拒绝原因：</b>{{ article.public_reject_reason || '未填写' }}
          </div>
          <Button v-if="!isAdminRole && article.public_request_status !== 'pending'" size="small" type="primary"
                  :loading="requesting" @click="requestPublic">
            {{ article.public_request_status === 'rejected' ? '重新申请公开' : '申请公开' }}
          </Button>
        </div>

        <div ref="articleContent" class="article-content markdown-body"
             v-html="formattedContent" v-katex v-highlight @click="handleContentClick"></div>

        <div class="article-actions">
          <Button :type="article.liked ? 'error' : 'default'" @click="toggleLike">
            ❤ 点赞 {{ article.like_count || 0 }}
          </Button>
          <Button :type="article.favorited ? 'warning' : 'default'" style="margin-left: 8px"
                  @click="toggleFavorite">
            ⭐ 收藏 {{ article.favorite_count || 0 }}
          </Button>
          <Button v-if="isOwnArticle" type="primary" style="margin-left: 8px" @click="editArticle">
            编辑
          </Button>
          <Button v-if="isOwnArticle" type="error" ghost style="margin-left: 8px"
                  :loading="deleting" @click="deleteArticle">
            删除
          </Button>
        </div>

        <div class="comment-section">
          <h3 class="section-title">评论（{{ comments.length }}）</h3>
          <div class="comment-editor">
            <Input v-model="commentText" type="textarea" :rows="3"
                   placeholder="写下你的评论..." maxlength="2000" show-word-limit/>
            <Button type="primary" style="margin-top: 8px" :loading="commentLoading"
                    @click="submitComment">发表评论</Button>
          </div>
          <div class="comment-list">
            <div v-for="item in comments" :key="item.id" class="comment-item">
              <div class="comment-head">
                <b>{{ item.username }}</b><user-title :username="item.username"></user-title>
                <span>{{ item.create_time }}</span>
                <a v-if="canDelete(item)" class="comment-delete" @click="deleteComment(item)">删除</a>
              </div>
              <div class="comment-content">{{ item.content }}</div>
            </div>
            <div v-if="!comments.length" class="empty">还没有评论，来抢沙发吧</div>
          </div>
        </div>
      </Panel>
    </div>
  </div>
</template>

<script>
  import api from '@oj/api'
  import { renderMarkdown } from '@/utils/markdown'

  export default {
    name: 'ArticleDetail',
    data () {
      return {
        article: {},
        comments: [],
        commentText: '',
        commentLoading: false,
        requesting: false,
        deleting: false
      }
    },
    computed: {
      formattedContent () {
        const c = (this.article && this.article.content) || ''
        // 统一交给 renderMarkdown：
        // - 以 HTML 标签开头的内容原样渲染
        // - Markdown / 纯文本内容会被渲染，且保留换行、转义防注入
        return renderMarkdown(c)
      },
      isOwnArticle () {
        const user = this.$store.getters.user || {}
        return !!user.username && this.article.created_by === user.username
      },
      articleTags () {
        if (Array.isArray(this.article.tags) && this.article.tags.length) return this.article.tags
        return this.article.category ? [this.article.category] : []
      },
      isAdminRole () {
        return !!this.$store.getters.isAdminRole
      }
    },
    mounted () {
      this.loadArticle()
      this.loadComments()
    },
    methods: {
      loadArticle () {
        api.getArticle(this.$route.params.articleID).then(res => {
          this.article = res.data.data || {}
          this.$nextTick(() => {
            this.lazyImages()
            this.wrapArticleTables()
          })
        }, () => {
          this.$Message.error('文章不存在或已下架')
          this.$router.push({name: 'article-list'})
        })
      },
      handleContentClick (event) {
        let element = event.target
        if (element && element.nodeType !== 1) element = element.parentElement
        const anchor = element && element.closest ? element.closest('a[href]') : null
        if (!anchor) return
        const href = anchor.getAttribute('href') || ''
        if (href.charAt(0) !== '#') return
        const target = this.findAnchorTarget(href.slice(1))
        if (!target) return
        event.preventDefault()
        this.scrollToAnchor(target)
        try {
          const hashTarget = target.id || decodeURIComponent(href.slice(1))
          if (window.history && window.history.replaceState) {
            window.history.replaceState(null, '', window.location.pathname + window.location.search + '#' + encodeURIComponent(hashTarget))
          }
        } catch (e) {
          // ignore malformed hash
        }
      },
      findAnchorTarget (fragment) {
        const content = this.$refs.articleContent
        if (!content) return null
        let decoded = String(fragment || '')
        try {
          decoded = decodeURIComponent(decoded)
        } catch (e) {
          // keep raw fragment
        }
        if (!decoded) return null
        let target = document.getElementById(decoded)
        if (target && content.contains(target)) return target
        const named = document.getElementsByName(decoded)
        for (let i = 0; i < named.length; i++) {
          if (content.contains(named[i])) return named[i]
        }
        const wanted = this.anchorKeys(decoded)
        if (!wanted.length) return null
        const headings = content.querySelectorAll('h1,h2,h3,h4,h5,h6')
        for (let i = 0; i < headings.length; i++) {
          const heading = headings[i]
          const candidates = this.anchorKeys(heading.id || '').concat(this.anchorKeys(heading.textContent || ''))
          if (candidates.some(key => wanted.indexOf(key) !== -1)) return heading
        }
        return null
      },
      anchorKeys (value) {
        const raw = String(value || '').trim()
        if (!raw) return []
        const variants = [
          raw,
          raw.replace(/^\d+(?:\.\d+)*[.、]?\s*/, ''),
          raw.replace(/^[一二三四五六七八九十百千]+[、.．]\s*/, ''),
          raw.replace(/^第[一二三四五六七八九十百千\d]+[章节部分条]?\s*/, '')
        ]
        const keys = []
        variants.forEach((item) => {
          const key = this.normalizeAnchorKey(item)
          if (key && keys.indexOf(key) === -1) keys.push(key)
        })
        return keys
      },
      normalizeAnchorKey (value) {
        return String(value || '')
          .toLowerCase()
          .replace(/<[^>]*>/g, '')
          .replace(/@@OJRAW(?:IMG|INLINE)\d+@@/g, '')
          .replace(/[^\w\u3400-\u9fff]+/g, '')
      },
      scrollToAnchor (target) {
        const header = document.querySelector('#header')
        const offset = (header ? header.getBoundingClientRect().height : 56) + 18
        const top = target.getBoundingClientRect().top + window.pageYOffset - offset
        window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' })
      },
      lazyImages () {
        document.querySelectorAll('.article-content img').forEach(img => {
          img.setAttribute('loading', 'lazy')
        })
      },
      wrapArticleTables () {
        const content = this.$refs.articleContent
        if (!content) return
        content.querySelectorAll('table').forEach(table => {
          const parent = table.parentElement
          if (!parent || parent.classList.contains('md-table-wrap') ||
              parent.classList.contains('article-table-wrap')) return
          if (table.tBodies.length && table.tBodies[0].rows.length &&
              table.tBodies[0].rows[0].querySelector('th')) {
            table.classList.add('has-tbody-head')
          }
          const wrap = document.createElement('div')
          wrap.className = 'article-table-wrap'
          parent.insertBefore(wrap, table)
          wrap.appendChild(table)
        })
      },
      loadComments () {
        api.getArticleComments(this.$route.params.articleID).then(res => {
          this.comments = (res.data.data || {}).results || []
        }, () => {})
      },
      toggleLike () {
        api.likeArticle(this.$route.params.articleID).then(res => {
          let data = res.data.data || {}
          this.article.liked = data.liked
          this.article.like_count = data.like_count
        }, () => {})
      },
      toggleFavorite () {
        api.favoriteArticle(this.$route.params.articleID).then(res => {
          let data = res.data.data || {}
          this.article.favorited = data.favorited
          this.article.favorite_count = data.favorite_count
        }, () => {})
      },
      requestPublic () {
        this.requesting = true
        api.requestArticlePublic(this.article.id).then(res => {
          this.requesting = false
          const data = res.data.data || {}
          this.article.public_request_status = data.public_request_status || 'pending'
          this.$success('公开申请已提交，请等待管理员审核')
          this.loadArticle()
        }, () => {
          this.requesting = false
        })
      },
      editArticle () {
        this.$router.push({name: 'article-edit', params: {articleID: this.article.id}})
      },
      deleteArticle () {
        this.$Modal.confirm({
          title: '删除文章',
          content: '确定删除这篇文章吗？文章中的图片也会一并删除，且无法恢复。',
          okText: '确定删除',
          cancelText: '取消',
          onOk: () => {
            this.deleting = true
            return api.deleteOwnArticle(this.article.id).then(() => {
              this.deleting = false
              this.$Message.success('文章已删除')
              this.$router.replace({name: 'article-list'})
            }, () => {
              this.deleting = false
            })
          }
        })
      },
      canDelete (item) {
        const user = this.$store.getters.user || {}
        if (user.admin_type === 'Admin' || user.admin_type === 'Super Admin') {
          return true
        }
        return !!item.mine
      },
      deleteComment (item) {
        this.$Modal.confirm({
          title: '删除评论',
          content: '确定删除该评论吗？',
          onOk: () => {
            api.deleteArticleComment(item.id).then(() => {
              this.loadComments()
              this.loadArticle()
            }, () => {})
          }
        })
      },
      submitComment () {
        const content = (this.commentText || '').trim()
        if (!content) {
          this.$Message.warning('评论不能为空')
          return
        }
        this.commentLoading = true
        api.postArticleComment(this.$route.params.articleID, content).then(() => {
          this.commentLoading = false
          this.commentText = ''
          this.loadComments()
          this.loadArticle()
        }, () => {
          this.commentLoading = false
        })
      }
    }
  }
</script>

<style scoped lang="less">
  #main {
    flex: auto;
    min-width: 0;
  }
  .back {
    margin-right: 10px;
  }
  .title {
    font-size: 16px;
    font-weight: 600;
  }
  .article-meta {
    margin-bottom: 16px;
    color: #80848f;
    font-size: 12px;
    span {
      margin-right: 12px;
    }
  }
  .article-content {
    font-size: 14px;
    line-height: 1.8;
    /deep/ img {
      max-width: 100%;
    }
    /deep/ h1, /deep/ h2, /deep/ h3, /deep/ h4, /deep/ h5, /deep/ h6 {
      scroll-margin-top: 78px;
    }
  }
  .private-notice {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 14px;
    padding: 10px 14px;
    border: 1px solid #ffe0b2;
    border-radius: 6px;
    background: #fff8e6;
    color: #b26a00;
    font-size: 13px;
    .ivu-icon {
      font-size: 17px;
    }
    button {
      margin-left: auto;
    }
    .reject-reason {
      width: 100%;
      padding: 8px 10px;
      border-radius: 4px;
      background: rgba(252, 85, 49, 0.08);
      color: #a33a1c;
      line-height: 1.6;
      word-break: break-word;
    }
  }
  .article-actions {
    margin: 18px 0 6px;
  }
  .comment-section {
    margin-top: 24px;
    border-top: 1px solid #eee;
    padding-top: 16px;
  }
  .section-title {
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 10px;
  }
  .comment-list {
    margin-top: 14px;
  }
  .comment-item {
    border-bottom: 1px solid #f5f5f5;
    padding: 10px 0;
  }
  .comment-head {
    color: #80848f;
    font-size: 12px;
    margin-bottom: 4px;
    span {
      margin-left: 10px;
    }
  }
  .comment-delete {
    color: #ed4014;
    margin-left: 12px;
    cursor: pointer;
    font-size: 12px;
  }
  .comment-content {
    font-size: 14px;
    white-space: pre-wrap;
  }
  .empty {
    text-align: center;
    color: #999;
    padding: 20px 0;
  }
</style>
