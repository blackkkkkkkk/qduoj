<template>
  <div class="flex-container">
    <div id="main">
      <Panel shadow>
        <div slot="title">文章中心</div>
        <div slot="extra">
          <Button v-if="canPublish" type="primary" size="small" icon="ios-create"
                  style="margin-right: 8px" @click="openPublish">发布文章</Button>
          <Select v-model="category" style="width: 150px" @on-change="loadArticles(1)">
            <Option value="">全部分类</Option>
            <Option v-for="item in categories" :key="item" :value="item">{{ item }}</Option>
          </Select>
          <Select v-model="filterType" style="width: 130px; margin-left: 8px" @on-change="loadArticles(1)">
            <Option value="">全部文章</Option>
            <Option value="favorited">我的收藏</Option>
            <Option value="liked">我点赞的</Option>
          </Select>
        </div>
        <div class="article-list">
          <div v-for="item in articles" :key="item.id" class="article-row" @click="goDetail(item.id)">
            <div class="article-title">
              <Tag v-if="item.pinned" color="red">置顶</Tag>
              {{ item.title }}
            </div>
            <div class="article-meta">
              <Tag color="blue">{{ item.category }}</Tag>
              <span>{{ item.created_by }}</span>
              <span>{{ item.create_time }}</span>
              <span class="stats">❤ {{ item.like_count || 0 }} · ⭐ {{ item.favorite_count || 0 }} · 💬 {{ item.comment_count || 0 }}</span>
            </div>
          </div>
          <div v-if="!articles.length" class="empty">暂无文章</div>
        </div>
        <Pagination :total="total" :page-size="limit" @on-change="loadArticles"
                    :current.sync="page"></Pagination>
      </Panel>

      <Modal v-model="publishVisible" title="发布文章" :mask-closable="false" width="780">
        <Input v-model="publishForm.title" placeholder="文章标题" style="margin-bottom: 10px"/>
        <Select v-model="publishForm.category" placeholder="分类"
                style="width: 200px; margin-bottom: 10px">
          <Option v-for="item in categories" :key="item" :value="item">{{ item }}</Option>
        </Select>
        <div style="margin-bottom: 10px">
          置顶 <i-switch v-model="publishForm.pinned"/>
        </div>
        <Input v-model="publishForm.content" type="textarea" :rows="12"
               placeholder="文章内容（支持 HTML / Markdown，可包含图片）"/>
        <div slot="footer">
          <Button @click="publishVisible = false">取消</Button>
          <Button type="primary" :loading="saving" @click="submitPublish">发布</Button>
        </div>
      </Modal>
    </div>
  </div>
</template>

<script>
  import api from '@oj/api'
  import Pagination from '@oj/components/Pagination'

  export default {
    name: 'ArticleList',
    components: { Pagination },
    data () {
      return {
        articles: [],
        total: 0,
        page: 1,
        limit: 20,
        category: '',
        filterType: '',
        categories: [],
        publishVisible: false,
        saving: false,
        publishForm: {title: '', category: '', content: '', pinned: false}
      }
    },
    computed: {
      canPublish () {
        const user = this.$store.getters.user || {}
        return user.admin_type === 'Admin' || user.admin_type === 'Super Admin'
      }
    },
    mounted () {
      this.loadCategories()
      this.loadArticles(1)
    },
    methods: {
      openPublish () {
        this.publishForm = {
          title: '',
          category: this.categories[0] || '公告',
          content: '',
          pinned: false
        }
        this.publishVisible = true
      },
      submitPublish () {
        if (!this.publishForm.title || !this.publishForm.title.trim()) {
          this.$warning('标题不能为空')
          return
        }
        this.saving = true
        api.createArticle({
          title: this.publishForm.title,
          category: this.publishForm.category,
          content: this.publishForm.content,
          pinned: this.publishForm.pinned
        }).then(() => {
          this.saving = false
          this.publishVisible = false
          this.$info('文章已发布')
          this.loadArticles(1)
        }, () => {
          this.saving = false
        })
      },
      loadCategories () {
        api.getArticleCategories().then(res => {
          this.categories = (res.data.data || []).map(item => item.name)
        }, () => {})
      },
      loadArticles (page) {
        if (page) {
          this.page = page
        }
        api.getArticles({
          offset: (this.page - 1) * this.limit,
          limit: this.limit,
          category: this.category || undefined,
          filter: this.filterType || undefined
        }).then(res => {
          let data = res.data.data || {}
          this.articles = data.results || []
          this.total = data.total || 0
        }, () => {})
      },
      goDetail (id) {
        this.$router.push({name: 'article-detail', params: {articleID: id}})
      }
    }
  }
</script>

<style scoped lang="less">
  #main {
    flex: auto;
  }
  .article-list {
    margin-bottom: 16px;
  }
  .article-row {
    padding: 14px 6px;
    border-bottom: 1px solid #f0f0f0;
    cursor: pointer;
    transition: background 0.15s;
    &:hover {
      background: #f8faff;
    }
  }
  .article-title {
    font-size: 15px;
    font-weight: 600;
    color: #2d8cf0;
    margin-bottom: 6px;
  }
  .article-meta {
    .stats {
      color: #ff7875;
      margin-left: 8px;
    }
    font-size: 12px;
    color: #80848f;
    span {
      margin-right: 12px;
    }
  }
  .empty {
    text-align: center;
    color: #999;
    padding: 40px 0;
  }
</style>
