<template>
  <div class="flex-container">
    <div id="main">
      <Panel shadow>
        <div slot="title">文章中心</div>
        <div slot="extra">
          <Button v-if="canPublish" type="primary" size="small" icon="ios-create"
                  style="margin-right: 8px" @click="openPublish">发布文章</Button>
          <Select v-model="category" style="width: 150px" @on-change="loadArticles(1)">
            <Option value="">全部标签</Option>
            <Option v-for="item in categories" :key="item" :value="item">{{ item }}</Option>
          </Select>
          <Select v-model="filterType" style="width: 130px; margin-left: 8px" @on-change="loadArticles(1)">
            <Option value="">全部文章</Option>
            <Option value="my">我的文章</Option>
            <Option value="favorited">我的收藏</Option>
            <Option value="liked">我点赞的</Option>
          </Select>
        </div>
        <div class="article-list">
          <div v-for="item in articles" :key="item.id" class="article-row" @click="goDetail(item.id)">
            <div class="article-title">
              <Tag v-if="item.pinned" color="red">置顶</Tag>
              <Tag v-if="isMyArticle(item)" :color="item.visible ? 'green' : (item.public_request_status === 'pending' ? 'orange' : (item.public_request_status === 'rejected' ? 'red' : 'default'))">
                {{ visibilityText(item) }}
              </Tag>
              {{ item.title }}
            </div>
            <div class="article-meta">
              <Tag v-for="tag in articleTags(item)" :key="tag" color="blue">{{ tag }}</Tag>
              <span>{{ item.created_by }}<user-title :username="item.created_by"></user-title></span>
              <span>{{ item.create_time }}</span>
              <span class="stats">❤ {{ item.like_count || 0 }} · ⭐ {{ item.favorite_count || 0 }} · 💬 {{ item.comment_count || 0 }}</span>
              <Button v-if="!isAdminRole && isMyArticle(item) && !item.visible && item.public_request_status !== 'pending'"
                      size="small" type="primary" ghost class="apply-btn"
                      @click.stop="requestPublic(item)">
                {{ item.public_request_status === 'rejected' ? '重新申请公开' : '申请公开' }}
              </Button>
              <div v-if="!isAdminRole && isMyArticle(item) && item.public_request_status === 'rejected'" class="reject-reason">
                <b>拒绝原因：</b>{{ item.public_reject_reason || '未填写' }}
              </div>
            </div>
          </div>
          <div v-if="!articles.length" class="empty">暂无文章</div>
        </div>
        <Pagination :total="total" :page-size="limit" @on-change="loadArticles"
                    :current.sync="page"></Pagination>
      </Panel>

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
      }
    },
    computed: {
      canPublish () {
        return !!this.$store.getters.isAuthenticated
      },
      isAdminRole () {
        return !!this.$store.getters.isAdminRole
      }
    },
    mounted () {
      const filter = this.$route.query.filter
      if (['my', 'favorited', 'liked'].indexOf(filter) !== -1) {
        this.filterType = filter
      }
      this.loadCategories()
      this.loadArticles(1)
    },
    methods: {
      openPublish () {
        this.$router.push({name: 'article-publish'})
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
      isMyArticle (item) {
        const user = this.$store.getters.user || {}
        return !!user.username && item.created_by === user.username
      },
      articleTags (item) {
        return Array.isArray(item.tags) && item.tags.length ? item.tags : (item.category ? [item.category] : [])
      },
      visibilityText (item) {
        if (item.visible) return '已公开'
        if (item.public_request_status === 'pending') return '公开申请审核中'
        if (item.public_request_status === 'rejected') return '公开申请未通过'
        return '仅自己可见'
      },
      requestPublic (item) {
        api.requestArticlePublic(item.id).then(() => {
          this.$success('公开申请已提交，请等待管理员审核')
          this.loadArticles()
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
    .reject-reason {
      display: block;
      width: 100%;
      margin-top: 6px;
      padding: 6px 10px;
      border-radius: 4px;
      background: #fff2ed;
      color: #a33a1c;
      font-size: 12px;
      line-height: 1.6;
      word-break: break-word;
      box-sizing: border-box;
    }
    .apply-btn {
      margin-left: 8px;
    }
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
