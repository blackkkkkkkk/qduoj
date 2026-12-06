<template>
  <div class="view">
    <Panel title="文章管理">
      <div class="toolbar">
        <el-button type="primary" size="small" @click="openCreate">新建文章</el-button>
        <el-button size="small" @click="categoryDialogVisible = true">分类管理</el-button>
      </div>
      <el-table :data="articles" v-loading="loading">
        <el-table-column prop="title" label="标题"></el-table-column>
        <el-table-column prop="category" label="分类" width="120"></el-table-column>
        <el-table-column prop="created_by" label="作者" width="120"></el-table-column>
        <el-table-column label="置顶" width="90">
          <template slot-scope="{row}">
            <el-tag v-if="row.pinned" type="danger">置顶</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180"></el-table-column>
        <el-table-column label="操作" width="160">
          <template slot-scope="{row}">
            <el-button size="mini" @click="openEdit(row)">编辑</el-button>
            <el-button size="mini" type="danger" @click="remove(row)">删除</el-button>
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
        <el-form-item label="分类">
          <el-select v-model="form.category">
            <el-option v-for="item in categories" :key="item" :label="item" :value="item"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="置顶">
          <el-switch v-model="form.pinned"></el-switch>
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

    <el-dialog title="分类管理" :visible.sync="categoryDialogVisible" width="480px">
      <div class="category-add">
        <el-input v-model="newCategoryName" placeholder="分类名称" style="width: 300px"></el-input>
        <el-button type="primary" style="margin-left: 8px" @click="addCategory">添加</el-button>
      </div>
      <div class="category-list">
        <el-tag v-for="item in categoryList" :key="item.id" closable
                style="margin: 4px 8px 4px 0" @close="removeCategory(item)">
          {{ item.name }}
        </el-tag>
        <span v-if="!categoryList.length" class="empty-hint">暂无分类</span>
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
        form: {title: '', content: '', category: '公告', pinned: false}
      }
    },
    mounted () {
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
        api.getAdminArticles({offset: (this.page - 1) * this.limit, limit: this.limit}).then(res => {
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
        this.form = {title: '', content: '', category: '公告', pinned: false}
        this.dialogVisible = true
      },
      openEdit (row) {
        this.editId = row.id
        api.getAdminArticles({id: row.id}).then(res => {
          let data = res.data.data || {}
          this.form = {title: data.title, content: data.content, category: data.category, pinned: data.pinned}
          this.dialogVisible = true
        }, () => {})
      },
      save () {
        if (!this.form.title) {
          this.$error('请填写标题')
          return
        }
        let func = this.editId ? 'updateArticle' : 'createArticle'
        let data = {...this.form}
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
