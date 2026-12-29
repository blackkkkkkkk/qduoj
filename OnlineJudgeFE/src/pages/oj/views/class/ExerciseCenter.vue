<template>
  <div class="exercise-center">
    <Panel shadow>
      <div slot="title">题单</div>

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
           :mask-closable="false" width="820">
      <Form :label-width="90">
        <FormItem label="题单名称">
          <Input v-model="form.title" placeholder="题单名称"/>
        </FormItem>
        <FormItem label="题单描述">
          <Input v-model="form.description" type="textarea" :rows="3" placeholder="简单描述题单内容"/>
        </FormItem>
        <FormItem label="题单类型">
          <RadioGroup v-model="form.category">
            <Radio v-if="canCreateCategories.includes('official')" label="official">官方题单</Radio>
            <Radio v-if="canCreateCategories.includes('teacher')" label="teacher">老师推荐</Radio>
            <Radio v-if="canCreateCategories.includes('mine')" label="mine">我的题单</Radio>
          </RadioGroup>
        </FormItem>
        <FormItem label="公开">
          <i-switch v-model="form.visible"/>
          <span class="hint">公开后所有用户可见；私有仅自己可见</span>
        </FormItem>
        <template v-if="form.id">
          <FormItem label="题目分组">
            <div class="section-add">
              <Input v-model="sectionName" placeholder="分组名称，如 1.双分支" style="width: 260px"
                     @on-enter="addSection"/>
              <Button type="primary" size="small" style="margin-left: 8px" @click="addSection">添加分组</Button>
            </div>
            <div class="section-list" v-if="form.sections.length">
              <Tag v-for="section in form.sections" :key="section.id" color="blue"
                   :name="String(section.id)" closable @on-close="removeSection(section)">
                {{ section.name }}
              </Tag>
            </div>
            <p class="hint" v-else>还没有分组，可以先添加分组，再给题目分组</p>
          </FormItem>
          <FormItem label="添加题目">
            <div class="problem-add">
              <Input v-model="problemIds" placeholder="题目 ID，逗号分隔，如 A1,A2"
                     style="width: 300px" @on-enter="addProblems"/>
              <Select v-model="addSectionId" style="width: 170px; margin-left: 8px" placeholder="归入分组（可选）">
                <Option :value="0">未分组</Option>
                <Option v-for="section in form.sections" :key="section.id" :value="section.id">
                  {{ section.name }}
                </Option>
              </Select>
              <Button type="primary" size="small" style="margin-left: 8px" @click="addProblems">添加题目</Button>
            </div>
            <Table :columns="problemColumns" :data="form.problems" size="small" border
                   style="margin-top: 10px"></Table>
          </FormItem>
        </template>
      </Form>
      <div slot="footer">
        <Button @click="editVisible = false">取消</Button>
        <Button type="primary" :loading="saving" @click="save">保存</Button>
      </div>
    </Modal>

    <Modal v-model="detailVisible" :title="detail.title" width="820">
      <p class="detail-desc">{{ detail.description }}</p>
      <p class="detail-meta">
        创建人：{{ detail.created_by && detail.created_by.username }}<user-title v-if="detail.created_by" :username="detail.created_by.username"></user-title>
        · 题数：{{ (detail.problems || []).length }}
        · 类型：{{ detail.category === 'official' ? '官方题单' : '老师推荐' }}
      </p>

      <div v-for="group in detailGroups" :key="group.key" class="group-card">
        <div class="group-head">
          <span class="group-name">{{ group.name }}</span>
          <span class="group-right">
            <Button v-if="canManage && group.id" size="small" type="primary" ghost
                    style="margin-right: 4px" @click.native="moveSection(group.id, 'up')">↑</Button>
            <Button v-if="canManage && group.id" size="small" type="primary" ghost
                    style="margin-right: 8px" @click.native="moveSection(group.id, 'down')">↓</Button>
            <span class="group-count">共 {{ group.problems.length }} 题</span>
          </span>
        </div>
        <Table :columns="detailColumns" :data="group.problems" size="small" border></Table>
      </div>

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
        sectionName: '',
        addSectionId: 0,
        form: {id: null, title: '', description: '', category: 'official', visible: true, problems: [], sections: []},
        detail: {},
        columns: [
          {title: '序号', width: 70, render: (h, params) => h('span', params.index + 1)},
          {title: '题单名称', minWidth: 180, render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.openDetail(params.row)}
          }, params.row.title)},
          {title: '类型', width: 110, render: (h, params) => h('Tag', {
            props: {color: params.row.category === 'official' ? 'blue' : 'green'}
          }, params.row.category === 'official' ? '官方' : params.row.category === 'teacher' ? '老师推荐' : '我的题单')},
          {title: '题单类型', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.visible ? 'cyan' : 'default'}
          }, params.row.visible ? '公开' : '私有')},
          {title: '题数', width: 80, render: (h, params) => h('span', params.row.problem_count)},
          {title: '创建时间', width: 130, render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '创建人', width: 170, render: (h, params) => params.row.created_by ? h('span', [
            params.row.created_by.username,
            h('UserTitle', {props: {username: params.row.created_by.username}})
          ]) : h('span', '')},
          {title: '操作', width: 300, render: (h, params) => h('div', [
            this.canManage ? h('Button', {
              props: {size: 'small', type: 'primary', ghost: true},
              nativeOn: {click: () => this.moveExercise(params.row, 'up')}
            }, '↑') : null,
            this.canManage ? h('Button', {
              props: {size: 'small', type: 'primary', ghost: true},
              style: {marginLeft: '4px'},
              nativeOn: {click: () => this.moveExercise(params.row, 'down')}
            }, '↓') : null,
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
          {title: '#', width: 80, render: (h, params) => h('span', params.index + 1)},
          {title: '题目', render: (h, params) => h('span', params.row._id + ' · ' + params.row.title)},
          {title: '难度', width: 90, render: (h, params) => h('span', params.row.difficulty)},
          {title: '分组', width: 160, render: (h, params) => h('Select', {
            props: {value: params.row.section_id || 0, size: 'small'},
            on: {'on-change': (value) => this.setProblemSection(params.row, value)}
          }, [h('Option', {props: {value: 0}}, '未分组')].concat(
            this.form.sections.map(section => h('Option', {props: {value: section.id}}, section.name))))},
          {title: '操作', width: 90, render: (h, params) => h('Button', {
            props: {size: 'small', type: 'error'},
            on: {click: () => this.removeProblem(params.row)}
          }, '移除')}
        ],
        detailColumns: [
          {title: '#', width: 80, render: (h, params) => h('span', params.index + 1)},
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
    computed: {
      canCreateCategories () {
        const user = this.$store.getters.user || {}
        if (user.admin_type === 'Super Admin') return ['official', 'teacher', 'mine']
        if (user.admin_type === 'Admin') return ['teacher', 'mine']
        return ['mine']
      },
      canManage () {
        const user = this.$store.getters.user || {}
        return user.admin_type === 'Admin' || user.admin_type === 'Super Admin'
      },
      detailGroups () {
        const problems = this.detail.problems || []
        const sections = this.detail.sections || []
        const groups = []
        sections.forEach(section => {
          const items = problems.filter(item => item.section_id === section.id)
          if (items.length) {
            groups.push({key: 's' + section.id, id: section.id, name: section.name, problems: items})
          }
        })
        const ungrouped = problems.filter(item => !item.section_id)
        if (ungrouped.length) {
          groups.push({key: 'ungrouped', name: '未分组', problems: ungrouped})
        }
        return groups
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
        this.form = {id: null, title: '', description: '', category: this.canCreateCategories[0], visible: true, problems: [], sections: []}
        this.problemIds = ''
        this.sectionName = ''
        this.addSectionId = 0
        this.editVisible = true
      },
      openEdit (row) {
        this.form = {id: row.id, title: row.title, description: row.description,
          category: row.category, visible: row.visible, problems: [], sections: []}
        this.problemIds = ''
        this.sectionName = ''
        this.addSectionId = 0
        api.getExerciseCenterDetail(row.id).then(res => {
          this.form.sections = res.data.data.sections || []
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
        request.then(res => {
          this.saving = false
          if (!this.form.id) {
            this.form.id = res.data.data.id
            this.form.sections = []
            this.form.problems = []
          }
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
      moveExercise (row, direction) {
        api.moveExercise(row.id, direction).then(() => this.load(), () => {})
      },
      moveSection (sectionId, direction) {
        api.moveSection(sectionId, direction).then(() => {
          this.openDetail(this.detail)
        }, () => {})
      },
      openDetail (row) {
        api.getExerciseCenterDetail(row.id).then(res => {
          this.detail = res.data.data
          this.detailVisible = true
        }, () => {})
      },
      addSection () {
        const name = this.sectionName.trim()
        if (!name) {
          this.$error('请输入分组名称')
          return
        }
        api.createExerciseCenterSection(this.form.id, name).then(res => {
          this.form.sections.push(res.data.data)
          this.sectionName = ''
        }, () => {})
      },
      removeSection (section) {
        this.$Modal.confirm({
          title: '删除分组',
          content: '删除后该分组下的题目会变为未分组，确定删除吗？',
          onOk: () => {
            api.deleteExerciseCenterSection(section.id).then(() => {
              this.form.sections = this.form.sections.filter(item => item.id !== section.id)
              this.form.problems.forEach(item => {
                if (item.section_id === section.id) {
                  item.section_id = null
                }
              })
            }, () => {})
          }
        })
      },
      setProblemSection (row, sectionId) {
        api.setExerciseCenterProblemSection(this.form.id, row.id, sectionId || null).then(() => {
          row.section_id = sectionId || null
        }, () => {})
      },
      addProblems () {
        const ids = this.problemIds.trim()
        if (!ids) {
          this.$error('请输入题目 ID')
          return
        }
        api.addExerciseCenterProblem(this.form.id, ids, this.addSectionId || null).then(res => {
          this.$info('已添加 ' + res.data.data.added + ' 道题目')
          this.problemIds = ''
          api.getExerciseCenterDetail(this.form.id).then(r => {
            this.form.sections = r.data.data.sections || []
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
    .problem-add,
    .section-add {
      display: flex;
      align-items: center;
    }
    .section-list {
      margin-top: 10px;
      .ivu-tag {
        margin-bottom: 6px;
      }
    }
    .hint {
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
    .group-card {
      margin-bottom: 14px;
      border: 1px solid #d9ecff;
      border-radius: 6px;
      overflow: hidden;
      .group-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #4db6c6;
        padding: 10px 14px;
        .group-name {
          font-size: 15px;
          font-weight: 600;
          color: #fff;
        }
        .group-count {
          font-size: 13px;
          color: #fff;
        }
      }
    }
  }
</style>

<style lang="less">
  /* 题单详情弹窗分组标题：Modal 内容会转移到 body，scoped 样式失效，这里用全局样式 */
  .ivu-modal .group-card .group-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #4db6c6;
    padding: 10px 14px;
    .group-name {
      color: #fff;
      font-size: 15px;
      font-weight: 600;
    }
    .group-count {
      color: #fff;
      font-size: 13px;
    }
  }
</style>
