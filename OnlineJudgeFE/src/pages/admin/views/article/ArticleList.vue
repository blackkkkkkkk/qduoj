<template>
  <div class="view">
    <Panel title="文章管理">
      <div class="toolbar">
        <el-button type="primary" size="small" @click="openCreate">新建文章</el-button>
        <el-button size="small" @click="categoryDialogVisible = true">标签管理</el-button>
        <el-select v-model="publicFilter" size="small" style="margin-left: 10px; width: 170px"
                   @change="searchArticles">
          <el-option label="全部文章" value=""></el-option>
          <el-option label="待审核公开申请" value="pending"></el-option>
          <el-option label="公开申请已拒绝" value="rejected"></el-option>
        </el-select>
      </div>
      <el-table :data="articles" v-loading="loading">
        <el-table-column prop="title" label="标题"></el-table-column>
        <el-table-column label="标签" width="180">
          <template slot-scope="{row}">
            <el-tag v-for="tag in articleTags(row)" :key="tag" size="mini" style="margin: 2px 4px 2px 0">{{ tag }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_by" label="作者" width="120"></el-table-column>
        <el-table-column label="置顶" width="90">
          <template slot-scope="{row}">
            <el-tag v-if="row.pinned" type="danger">置顶</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="公开状态" width="160">
          <template slot-scope="{row}">
            <el-tag v-if="row.visible" type="success" size="mini">已公开</el-tag>
            <el-tag v-else type="info" size="mini">仅自己可见</el-tag>
            <div v-if="row.public_request_status === 'pending'" style="margin-top: 4px">
              <el-tag type="warning" size="mini">公开申请待审核</el-tag>
            </div>
            <div v-else-if="row.public_request_status === 'rejected'" style="margin-top: 4px">
              <el-tag type="danger" size="mini">公开申请已拒绝</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180"></el-table-column>
        <el-table-column label="操作" width="420">
          <template slot-scope="{row}">
            <el-button size="mini" @click="viewArticle(row)">查看</el-button>
            <el-button size="mini" @click="editArticle(row)">编辑</el-button>
            <el-button size="mini" type="danger" @click="remove(row)">删除</el-button>
            <template v-if="row.public_request_status === 'pending'">
              <el-button size="mini" type="success" @click="reviewPublic(row, 'approve')">通过公开</el-button>
              <el-button size="mini" type="warning" @click="reviewPublic(row, 'reject')">拒绝</el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        class="page"
        layout="prev, pager, next"
        :total="total"
        :page-size="limit"
        :current-page.sync="page"
        @current-change="loadArticles"
      ></el-pagination>
    </Panel>

    <el-dialog :title="editId ? '编辑文章' : '新建文章'" :visible.sync="dialogVisible" width="70%">
      <el-form label-position="top">
        <el-form-item label="标题" required>
          <el-input v-model="form.title"></el-input>
        </el-form-item>
        <el-form-item label="标签（可多选，最多 10 个）">
          <el-select v-model="form.tags" multiple placeholder="请选择标签" style="width: 100%">
            <el-option v-for="item in categories" :key="item" :label="item" :value="item"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="置顶">
          <el-switch v-model="form.pinned"></el-switch>
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="form.visible"></el-switch>
          <span style="margin-left: 8px; color: #909399; font-size: 12px">公开后所有用户可见</span>
        </el-form-item>
        <el-form-item label="内容（富文本）">
          <Simditor v-model="form.content"></Simditor>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </div>
    </el-dialog>

    <el-dialog title="标签管理" :visible.sync="categoryDialogVisible" width="480px">
      <div class="category-add">
        <el-input v-model="newCategoryName" placeholder="标签名称" style="width: 300px"></el-input>
        <el-button type="primary" style="margin-left: 8px" @click="addCategory">添加</el-button>
      </div>
      <div class="category-list">
        <el-tag v-for="item in categoryList" :key="item.id" closable
                style="margin: 4px 8px 4px 0" @close="removeCategory(item)">
          {{ item.name }}
        </el-tag>
        <span v-if="!categoryList.length" class="empty-hint">暂无标签</span>
      </div>
    </el-dialog>
  </div>
</template>

<script>
  import api from '../../api.js'
  import Simditor from '../../components/Simditor.vue'

  export default {
    name: 'ArticleList',
    components: { Simditor },
    data () {
      return {
        articles: [],
        total: 0,
        page: 1,
        limit: 10,
        loading: false,
        dialogVisible: false,
        editId: null,
        categories: [],
        categoryDialogVisible: false,
        categoryList: [],
        newCategoryName: '',
        publicFilter: '',
        form: {title: '', content: '', tags: [], pinned: false, visible: true}
      }
    },
    mounted () {
      if (this.$route.query.public_request) {
        this.publicFilter = this.$route.query.public_request
      }
      this.loadCategories()
      this.loadArticles()
    },
    methods: {
      loadCategories () {
        api.getArticleCategories().then(res => {
          this.categoryList = res.data.data || []
          this.categories = this.categoryList.map(item => item.name)
        }, () => {})
      },
      addCategory () {
        const name = (this.newCategoryName || '').trim()
        if (!name) {
          return
        }
        api.createArticleCategory(name).then(() => {
          this.newCategoryName = ''
          this.loadCategories()
        }, () => {})
      },
      removeCategory (item) {
        this.$confirm('确定删除分类「' + item.name + '」吗？').then(() => {
          api.deleteArticleCategory(item.id).then(() => this.loadCategories(), () => {})
        }).catch(() => {})
      },
      loadArticles () {
        this.loading = true
        api.getAdminArticles({offset: (this.page - 1) * this.limit, limit: this.limit, public_request: this.publicFilter || undefined}).then(res => {
          this.loading = false
          let data = res.data.data || {}
          this.articles = data.results || []
          this.total = data.total || 0
        }, () => {
          this.loading = false
        })
      },
      openCreate () {
        this.editId = null
        this.form = {title: '', content: '', tags: this.categories.length ? [this.categories[0]] : [], pinned: false, visible: true}
        this.dialogVisible = true
      },
      openEdit (row) {
        this.editId = row.id
        api.getAdminArticles({id: row.id}).then(res => {
          let data = res.data.data || {}
          const tags = Array.isArray(data.tags) && data.tags.length ? data.tags.slice() : [data.category || '公告']
          this.form = {title: data.title, content: data.content, tags, pinned: data.pinned, visible: data.visible !== false}
          this.dialogVisible = true
        }, () => {})
      },
      searchArticles () {
        this.page = 1
        this.loadArticles()
      },
      viewArticle (row) {
        window.open('/article/' + row.id, '_blank')
      },
      editArticle (row) {
        window.open('/article/edit/' + row.id, '_blank')
      },
      articleTags (row) {
        return Array.isArray(row.tags) && row.tags.length ? row.tags : (row.category ? [row.category] : [])
      },
      reviewPublic (row, action) {
        if (action === 'reject') {
          this.$prompt(`请填写拒绝原因（必填），将随拒绝通知一并发送给作者。`, `拒绝公开申请《${row.title}》`, {
            confirmButtonText: '确定拒绝',
            cancelButtonText: '取消',
            inputType: 'textarea',
            inputPlaceholder: '请写明拒绝原因，最多 500 字',
            inputValidator: (value) => {
              const reason = String(value || '').trim()
              if (!reason) return '请填写拒绝原因'
              if (reason.length > 500) return '拒绝原因不能超过 500 个字'
              return true
            }
          }).then(({value}) => {
            api.reviewArticlePublic({id: row.id, action: 'reject', reason: String(value || '').trim()}).then(() => {
              this.loadArticles()
            }, () => {})
          }).catch(() => {})
          return
        }
        this.$confirm(`确定通过《${row.title}》的公开申请吗？`, '审核公开申请', {type: 'warning'}).then(() => {
          api.reviewArticlePublic({id: row.id, action: 'approve'}).then(() => {
            this.loadArticles()
          }, () => {})
        }).catch(() => {})
      },
      save () {
        if (!this.form.title) {
          this.$error('请填写标题')
          return
        }
        if (!this.form.tags || !this.form.tags.length) {
          this.$error('请至少选择一个标签')
          return
        }
        let func = this.editId ? 'updateArticle' : 'createArticle'
        let data = {...this.form, category: this.form.tags[0], tags: this.form.tags.slice()}
        if (this.editId) data.id = this.editId
        api[func](data).then(() => {
          this.dialogVisible = false
          this.loadArticles()
        }, () => {})
      },
      remove (row) {
        this.$confirm('确定删除该文章吗？').then(() => {
          api.deleteArticle(row.id).then(() => this.loadArticles(), () => {})
        }).catch(() => {})
      }
    }
  }
</script>
