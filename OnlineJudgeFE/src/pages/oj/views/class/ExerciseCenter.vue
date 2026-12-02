<template>
  <div class="exercise-center">
    <Panel shadow>
      <div slot="title">题单中心</div>

      <div class="center-toolbar">
        <Tabs v-model="tab" @on-click="load">
          <TabPane label="官方题单" name="official"/>
          <TabPane label="老师推荐" name="teacher"/>
          <TabPane label="我的题单" name="mine"/>
        </Tabs>
        <div class="toolbar-right">
          <Input v-model="keyword" placeholder="题单名称" style="width: 200px" @on-enter="load"/>
          <Button icon="ios-search" style="margin-left: 8px" @click="load">搜索</Button>
          <Button type="primary" icon="plus" style="margin-left: 8px" @click="openCreate">创建题单</Button>
        </div>
      </div>

      <Table :columns="columns" :data="list" border></Table>
    </Panel>

    <Modal v-model="editVisible" :title="form.id ? '编辑题单' : '创建题单'"
           :mask-closable="false" width="760">
      <Form :label-width="90">
        <FormItem label="题单名称">
          <Input v-model="form.title" placeholder="题单名称"/>
        </FormItem>
        <FormItem label="题单描述">
          <Input v-model="form.description" type="textarea" :rows="3" placeholder="简单描述题单内容"/>
        </FormItem>
        <FormItem label="题单类型">
          <RadioGroup v-model="form.category">
            <Radio label="official">官方题单</Radio>
            <Radio label="teacher">老师推荐</Radio>
          </RadioGroup>
        </FormItem>
        <FormItem label="公开">
          <i-switch v-model="form.visible"/>
          <span class="hint">公开后所有用户可见；私有仅自己可见</span>
        </FormItem>
        <FormItem v-if="form.id" label="题目">
          <div class="problem-add">
            <Input v-model="problemIds" placeholder="题目 ID，逗号分隔，如 A1,A2"
                   style="width: 340px" @on-enter="addProblems"/>
            <Button type="primary" size="small" style="margin-left: 8px" @click="addProblems">添加题目</Button>
          </div>
          <Table :columns="problemColumns" :data="form.problems" size="small" border
                 style="margin-top: 10px"></Table>
        </FormItem>
      </Form>
      <div slot="footer">
        <Button @click="editVisible = false">取消</Button>
        <Button type="primary" :loading="saving" @click="save">保存</Button>
      </div>
    </Modal>

    <Modal v-model="detailVisible" :title="detail.title" width="780">
      <p class="detail-desc">{{ detail.description }}</p>
      <p class="detail-meta">
        创建人：{{ detail.created_by && detail.created_by.username }}
        · 题数：{{ (detail.problems || []).length }}
        · 类型：{{ detail.category === 'official' ? '官方题单' : '老师推荐' }}
      </p>
      <Table :columns="detailColumns" :data="detail.problems || []" size="small" border></Table>
      <div slot="footer">
        <Button @click="detailVisible = false">关闭</Button>
      </div>
    </Modal>
  </div>
</template>

<script>
  import api from '@oj/api'

  export default {
    name: 'exercise-center',
    data () {
      return {
        tab: 'official',
        keyword: '',
        list: [],
        editVisible: false,
        detailVisible: false,
        saving: false,
        problemIds: '',
        form: {id: null, title: '', description: '', category: 'official', visible: true, problems: []},
        detail: {},
        columns: [
          {title: '序号', width: 70, render: (h, params) => h('span', params.index + 1)},
          {title: '题单名称', minWidth: 180, render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.openDetail(params.row)}
          }, params.row.title)},
          {title: '类型', width: 110, render: (h, params) => h('Tag', {
            props: {color: params.row.category === 'official' ? 'blue' : 'green'}
          }, params.row.category === 'official' ? '官方' : '老师推荐')},
          {title: '题单类型', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.visible ? 'cyan' : 'default'}
          }, params.row.visible ? '公开' : '私有')},
          {title: '题数', width: 80, render: (h, params) => h('span', params.row.problem_count)},
          {title: '创建时间', width: 130, render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '创建人', width: 120, render: (h, params) => h('span', params.row.created_by && params.row.created_by.username)},
          {title: '操作', width: 220, render: (h, params) => h('div', [
            params.row.can_edit ? h('Button', {
              props: {size: 'small'},
              on: {click: () => this.openEdit(params.row)}
            }, '编辑') : null,
            params.row.can_edit ? h('Button', {
              props: {size: 'small', type: 'error'},
              style: {marginLeft: '4px'},
              on: {click: () => this.remove(params.row)}
            }, '删除') : null,
            h('Button', {
              props: {size: 'small', type: 'ghost'},
              style: {marginLeft: '4px'},
              on: {click: () => this.openDetail(params.row)}
            }, '查看题目')
          ])}
        ],
        problemColumns: [
          {title: '#', width: 60, render: (h, params) => h('span', params.index + 1)},
          {title: '题目', render: (h, params) => h('span', params.row._id + ' · ' + params.row.title)},
          {title: '难度', width: 90, render: (h, params) => h('span', params.row.difficulty)},
          {title: '操作', width: 90, render: (h, params) => h('Button', {
            props: {size: 'small', type: 'error'},
            on: {click: () => this.removeProblem(params.row)}
          }, '移除')}
        ],
        detailColumns: [
          {title: '#', width: 60, render: (h, params) => h('span', params.index + 1)},
          {title: '题目', render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.goProblem(params.row)}
          }, params.row._id + ' · ' + params.row.title)},
          {title: '难度', width: 100, render: (h, params) => h('span', params.row.difficulty)},
          {title: '状态', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.accepted ? 'green' : 'default'}
          }, params.row.accepted ? '已通过' : '未通过')}
        ]
      }
    },
    mounted () {
      this.load()
    },
    methods: {
      formatTime (value) {
        if (!value) return '—'
        const date = new Date(value)
        return date.getFullYear() + '-' + (date.getMonth() + 1) + '-' + date.getDate()
      },
      load () {
        api.getExerciseCenterList(this.tab, this.keyword).then(res => {
          this.list = res.data.data.results || []
        }, () => {})
      },
      openCreate () {
        this.form = {id: null, title: '', description: '', category: 'official', visible: true, problems: []}
        this.problemIds = ''
        this.editVisible = true
      },
      openEdit (row) {
        this.form = {id: row.id, title: row.title, description: row.description,
          category: row.category, visible: row.visible, problems: []}
        this.problemIds = ''
        api.getExerciseCenterDetail(row.id).then(res => {
          this.form.problems = res.data.data.problems || []
          this.editVisible = true
        }, () => {})
      },
      save () {
        if (!this.form.title.trim()) {
          this.$error('请填写题单名称')
          return
        }
        this.saving = true
        const data = {
          id: this.form.id,
          title: this.form.title,
          description: this.form.description,
          category: this.form.category,
          visible: this.form.visible
        }
        const request = this.form.id ? api.updateExerciseCenter(data) : api.createExerciseCenter(data)
        request.then(() => {
          this.saving = false
          this.editVisible = false
          this.$info(this.form.id ? '已保存' : '创建成功')
          this.load()
        }, () => {
          this.saving = false
        })
      },
      remove (row) {
        this.$Modal.confirm({
          title: '删除题单',
          content: '确定删除「' + row.title + '」吗？',
          onOk: () => {
            api.deleteExerciseCenter(row.id).then(() => {
              this.$info('已删除')
              this.load()
            }, () => {})
          }
        })
      },
      openDetail (row) {
        api.getExerciseCenterDetail(row.id).then(res => {
          this.detail = res.data.data
          this.detailVisible = true
        }, () => {})
      },
      addProblems () {
        const ids = this.problemIds.trim()
        if (!ids) {
          this.$error('请输入题目 ID')
          return
        }
        api.addExerciseCenterProblem(this.form.id, ids).then(res => {
          this.$info('已添加 ' + res.data.data.added + ' 道题目')
          this.problemIds = ''
          api.getExerciseCenterDetail(this.form.id).then(r => {
            this.form.problems = r.data.data.problems || []
          }, () => {})
        }, () => {})
      },
      removeProblem (row) {
        api.removeExerciseCenterProblem(this.form.id, row.id).then(() => {
          this.form.problems = this.form.problems.filter(item => item.id !== row.id)
        }, () => {})
      },
      goProblem (row) {
        this.detailVisible = false
        this.$router.push({name: 'problem-details', params: {problemID: row._id}})
      }
    }
  }
</script>

<style lang="less" scoped>
  .exercise-center {
    .center-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      margin-bottom: 10px;
      .toolbar-right {
        display: flex;
        align-items: center;
      }
    }
    .link {
      color: #2d8cf0;
    }
    .problem-add {
      display: flex;
      align-items: center;
    }
    .hint {
      margin-left: 8px;
      color: #80848f;
      font-size: 12px;
    }
    .detail-desc {
      color: #515a6e;
      margin-bottom: 6px;
    }
    .detail-meta {
      color: #80848f;
      font-size: 13px;
      margin-bottom: 12px;
    }
  }
</style>
