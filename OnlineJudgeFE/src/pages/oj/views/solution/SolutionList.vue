<template>
  <div id="solution-list">
    <Panel>
      <div slot="title" class="header">
        <span class="title">题解</span>
        <span class="problem-title" v-if="problem.title">
          · {{ problem._id }} {{ problem.title }}
        </span>
        <a class="back" @click="goProblem">返回题目</a>
      </div>
      <div slot="extra">
        <Button v-if="permission.can_publish" type="primary" icon="plus" @click="openCreate">
          发布题解
        </Button>
      </div>

      <Alert v-if="!permission.can_publish" type="info" show-icon>
        发布题解需要教师身份、刷题量达到 300，或由教师授予权限。当前通过题数：{{ permission.accepted_number }}。
      </Alert>

      <Table :columns="columns" :data="solutions" :loading="loading" border></Table>
      <div class="pagination">
        <Page :total="total" :page-size="limit" :current="page" show-total
              @on-change="onPageChange"></Page>
      </div>
    </Panel>

    <Modal v-model="createVisible" title="发布题解" :mask-closable="false" width="780">
      <Input v-model="form.title" placeholder="题解标题" style="margin-bottom: 10px"/>
      <Input v-model="form.content" type="textarea" :rows="12"
             placeholder="支持 Markdown：标题、列表、代码块、链接、粗体等"/>
      <p class="hint">发布后所有用户都可以点赞和评论。</p>
      <div slot="footer">
        <Button @click="createVisible = false">取消</Button>
        <Button type="primary" :loading="submitting" @click="submit">发布</Button>
      </div>
    </Modal>
  </div>
</template>

<script>
  import api from '@oj/api'

  export default {
    name: 'solution-list',
    data () {
      return {
        problem: {},
        permission: {can_publish: false, accepted_number: 0},
        solutions: [],
        total: 0,
        page: 1,
        limit: 20,
        loading: false,
        createVisible: false,
        submitting: false,
        form: {title: '', content: ''},
        columns: [
          {title: '标题', render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.goSolution(params.row)}
          }, params.row.title)},
          {title: '作者', width: 210, render: (h, params) => h('span', [
            params.row.author.username +
            (params.row.author.real_name ? '（' + params.row.author.real_name + '）' : ''),
            h('UserTitle', {props: {username: params.row.author.username}})
          ])},
          {title: '点赞', width: 90, key: 'like_count'},
          {title: '评论', width: 90, key: 'comment_count'},
          {title: '发布时间', width: 170, render: (h, params) => h('span',
            this.formatTime(params.row.create_time))}
        ]
      }
    },
    mounted () {
      this.loadProblem()
      this.loadPermission()
      this.loadList()
    },
    methods: {
      loadProblem () {
        api.getProblem(this.$route.params.problemID).then(res => {
          this.problem = res.data.data
        }, () => {})
      },
      loadPermission () {
        api.getSolutionPermission().then(res => {
          this.permission = res.data.data
        }, () => {})
      },
      loadList () {
        this.loading = true
        api.getSolutionList({
          problem_id: this.$route.params.problemID,
          offset: (this.page - 1) * this.limit,
          limit: this.limit
        }).then(res => {
          this.solutions = res.data.data.results
          this.total = res.data.data.total
          this.loading = false
        }, () => {
          this.loading = false
        })
      },
      onPageChange (page) {
        this.page = page
        this.loadList()
      },
      goProblem () {
        this.$router.push({name: 'problem-details', params: {problemID: this.$route.params.problemID}})
      },
      goSolution (row) {
        this.$router.push({name: 'solution-detail', params: {solutionId: row.id}})
      },
      openCreate () {
        this.form = {title: '', content: ''}
        this.createVisible = true
      },
      submit () {
        if (!this.form.title.trim() || !this.form.content.trim()) {
          this.$error('请填写标题和内容')
          return
        }
        this.submitting = true
        api.createSolution({
          problem_id: this.problem.id,
          title: this.form.title,
          content: this.form.content
        }).then(res => {
          this.submitting = false
          this.createVisible = false
          this.$info('发布成功')
          this.$router.push({name: 'solution-detail', params: {solutionId: res.data.data.id}})
        }, () => {
          this.submitting = false
        })
      },
      formatTime (value) {
        return value ? new Date(value).toLocaleString() : ''
      }
    }
  }
</script>

<style lang="less" scoped>
  #solution-list {
    .header {
      .title {
        font-size: 18px;
        font-weight: 600;
      }
      .problem-title {
        color: #666;
        margin-left: 8px;
      }
      .back {
        margin-left: 16px;
        color: #2d8cf0;
      }
    }
    .pagination {
      margin-top: 12px;
      text-align: right;
    }
    .hint {
      color: #80848f;
      font-size: 12px;
      margin-top: 6px;
    }
  }
</style>
