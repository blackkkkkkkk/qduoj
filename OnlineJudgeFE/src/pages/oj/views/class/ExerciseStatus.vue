<template>
  <div class="exercise-status">
    <div class="status-filters">
      <Select v-model="filters.result" clearable placeholder="测评结果" style="width: 140px">
        <Option v-for="item in resultOptions" :key="item.value" :value="item.value">{{ item.text }}</Option>
      </Select>
      <Select v-model="filters.language" clearable placeholder="语言" style="width: 140px; margin-left: 8px">
        <Option v-for="item in languages" :key="item" :value="item">{{ item }}</Option>
      </Select>
      <Input v-if="canManage" v-model="filters.username" placeholder="作者用户名"
             style="width: 160px; margin-left: 8px" @on-enter="search"/>
      <Checkbox v-if="canManage" v-model="filters.myself" style="margin-left: 8px"
                @on-change="search">只看自己</Checkbox>
      <Button type="primary" style="margin-left: 8px" @click="search">搜索</Button>
      <Button style="margin-left: 8px" @click="reset">重置</Button>
    </div>

    <Table :columns="columns" :data="rows" border :loading="loading">
    </Table>
    <div class="status-pagination">
      <Page :total="total" :page-size="limit" :current="page" show-total
            @on-change="onPageChange"></Page>
    </div>

    <Modal v-model="detailVisible" title="提交详情" :mask-closable="false" width="900">
      <div v-if="detail" class="detail-body">
        <p class="detail-meta">
          <span>运行 ID：{{ detail.id }}</span>
          <span>作者：{{ detail.username }}</span>
          <span>题目：{{ detail.problem__id }} · {{ detail.problem_title }}</span>
          <span>语言：{{ detail.language }}</span>
          <span>结果：{{ resultText(detail.result) }}</span>
          <span>提交时间：{{ formatTime(detail.create_time) }}</span>
        </p>
        <div v-if="detail.compile_error" class="compile-error">
          <p class="section-label">编译/运行错误信息</p>
          <pre>{{ detail.compile_error }}</pre>
        </div>
        <p class="section-label">代码</p>
        <pre class="code-block">{{ detail.code }}</pre>

        <p class="section-label">测试点</p>
        <Table v-if="detail.test_cases && detail.test_cases.length" :columns="caseColumns"
               :data="detail.test_cases" border size="small"></Table>
        <p v-else class="empty">没有测试点信息（可能是编译错误）。</p>
      </div>
      <div slot="footer">
        <Button @click="detailVisible = false">关闭</Button>
      </div>
    </Modal>

    <Modal v-model="caseVisible" :title="'测试点 ' + caseIndex + ' 详情'" :mask-closable="false"
           width="900">
      <div v-if="caseLoading" class="case-loading">加载中...</div>
      <template v-else>
        <div v-for="kind in ['input', 'output']" :key="kind" class="case-block">
          <div class="case-head">
            <span class="case-title">
              {{ kind === 'input' ? '输入' : '期望输出' }}
              <small v-if="caseData[kind]">（{{ formatSize(caseData[kind].size) }}）</small>
            </span>
            <span>
              <Button size="small" :disabled="!caseData[kind]" @click="copyCase(kind)">
                复制完整内容
              </Button>
              <Button size="small" type="primary" style="margin-left: 6px"
                      :disabled="!caseData[kind]" @click="downloadCase(kind)">下载</Button>
            </span>
          </div>
          <pre class="case-preview">{{ truncateCase(caseData[kind]) }}</pre>
        </div>
      </template>
      <div slot="footer">
        <Button @click="caseVisible = false">关闭</Button>
      </div>
    </Modal>
  </div>
</template>

<script>
  import api from '@oj/api'

  const RESULT_MAP = {
    '-2': {text: 'CE 编译错误', color: 'orange'},
    '-1': {text: 'WA 答案错误', color: 'red'},
    '0': {text: 'AC 通过', color: 'green'},
    '1': {text: 'TLE 时间超限', color: 'orange'},
    '2': {text: 'TLE 时间超限', color: 'orange'},
    '3': {text: 'MLE 内存超限', color: 'orange'},
    '4': {text: 'RE 运行错误', color: 'red'},
    '5': {text: 'SE 系统错误', color: 'red'},
    '6': {text: '等待', color: 'default'},
    '7': {text: '判题中', color: 'default'},
    '8': {text: '部分通过', color: 'orange'}
  }

  export default {
    name: 'exercise-status',
    props: {
      exerciseId: {type: Number, required: true},
      canManage: {type: Boolean, default: false}
    },
    data () {
      return {
        rows: [],
        total: 0,
        page: 1,
        limit: 20,
        loading: false,
        filters: {result: '', language: '', username: '', myself: false},
        languages: ['C', 'C++', 'Java', 'Python3', 'Golang', 'JavaScript'],
        resultOptions: [
          {value: '0', text: 'AC 通过'},
          {value: '-1', text: 'WA 答案错误'},
          {value: '-2', text: 'CE 编译错误'},
          {value: '1', text: 'TLE 时间超限'},
          {value: '3', text: 'MLE 内存超限'},
          {value: '4', text: 'RE 运行错误'},
          {value: '5', text: 'SE 系统错误'}
        ],
        detailVisible: false,
        detail: null,
        caseVisible: false,
        caseIndex: '',
        caseLoading: false,
        caseData: {input: null, output: null},
        columns: []
      }
    },
    computed: {
      caseColumns () {
        const columns = [
          {title: '#', key: 'index', width: 60},
          {title: '结果', width: 110, render: (h, params) => h('Tag', {
            props: {color: this.resultColor(params.row.result)}
          }, this.resultText(params.row.result))},
          {title: '时间', width: 90, render: (h, params) => h('span', params.row.cpu_time + ' ms')},
          {title: '内存', width: 100, render: (h, params) => h('span', params.row.memory + ' KB')},
          {title: '退出码', width: 80, render: (h, params) => h('span', String(params.row.exit_code))}
        ]
        if (this.canManage) {
          columns.push({
            title: '操作',
            width: 100,
            render: (h, params) => {
              if (params.row.result === 0) {
                return h('span', '—')
              }
              return h('Button', {
                props: {size: 'small'},
                on: {click: () => this.viewCase(params.row)}
              }, '查看')
            }
          })
        }
        return columns
      }
    },
    mounted () {
      this.columns = this.buildColumns()
      this.search()
    },
    methods: {
      buildColumns () {
        const columns = [
          {title: '运行 ID', key: 'id', width: 150},
          {title: '作者', width: 130, render: (h, params) => h('span',
            params.row.username + (params.row.real_name ? '（' + params.row.real_name + '）' : ''))},
          {title: '问题', render: (h, params) => h('span',
            params.row.problem__id + ' · ' + params.row.problem_title)},
          {title: '测评结果', width: 110, render: (h, params) => h('Tag', {
            props: {color: this.resultColor(params.row.result)}
          }, this.resultText(params.row.result))},
          {title: '分数', width: 70, render: (h, params) => h('span',
            params.row.score === null || params.row.score === undefined ? '—' : params.row.score)},
          {title: '时间', width: 90, render: (h, params) => h('span', (params.row.time_cost || 0) + ' MS')},
          {title: '内存', width: 100, render: (h, params) => h('span', (params.row.memory_cost || 0) + ' KB')},
          {title: '语言', key: 'language', width: 100},
          {title: '代码长度', key: 'code_length', width: 90},
          {title: '提交时间', width: 170, render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '操作', width: 90, render: (h, params) => h('Button', {
            props: {size: 'small'},
            on: {click: () => this.viewDetail(params.row)}
          }, '查看')}
        ]
        return columns
      },
      search () {
        this.page = 1
        this.load()
      },
      reset () {
        this.filters = {result: '', language: '', username: '', myself: false}
        this.page = 1
        this.load()
      },
      load () {
        this.loading = true
        api.getExerciseSubmissions({
          exercise_id: this.exerciseId,
          result: this.filters.result || undefined,
          language: this.filters.language || undefined,
          username: this.filters.username || undefined,
          myself: this.filters.myself ? 1 : undefined,
          offset: (this.page - 1) * this.limit,
          limit: this.limit
        }).then(res => {
          this.rows = res.data.data.results
          this.total = res.data.data.total
          this.loading = false
        }, () => {
          this.loading = false
        })
      },
      onPageChange (page) {
        this.page = page
        this.load()
      },
      viewDetail (row) {
        api.getExerciseSubmission(this.exerciseId, row.id).then(res => {
          this.detail = res.data.data
          this.detailVisible = true
        }, () => {})
      },
      viewCase (row) {
        this.caseIndex = row.index
        this.caseData = {input: null, output: null}
        this.caseVisible = true
        this.caseLoading = true
        api.getExerciseSubmissionCase(this.exerciseId, this.detail.id, row.index).then(res => {
          this.caseData = res.data.data
          this.caseLoading = false
        }, () => {
          this.caseLoading = false
        })
      },
      truncateCase (item) {
        if (!item || item.content === null || item.content === undefined) {
          return '（文件不存在或无法读取）'
        }
        const limit = 3000
        if (item.content.length <= limit) {
          return item.content
        }
        return item.content.slice(0, limit) +
          '\n\n……（内容较长，已省略显示；可复制完整内容或下载查看全部）'
      },
      formatSize (bytes) {
        if (bytes === null || bytes === undefined) return ''
        if (bytes < 1024) return bytes + ' B'
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
        return (bytes / 1024 / 1024).toFixed(1) + ' MB'
      },
      copyCase (kind) {
        const item = this.caseData[kind]
        if (!item) return
        this.$copyText(item.content).then(() => {
          this.$info((kind === 'input' ? '输入' : '期望输出') + '已复制')
        }, () => {
          this.$error('复制失败')
        })
      },
      downloadCase (kind) {
        const url = '/api/class/exercise_submission_case?exercise_id=' + this.exerciseId +
          '&submission_id=' + this.detail.id + '&test_case=' + this.caseIndex +
          '&kind=' + kind + '&download=1'
        window.open(url, '_blank')
      },
      resultText (value) {
        return (RESULT_MAP[String(value)] || {text: '未知'}).text
      },
      resultColor (value) {
        return (RESULT_MAP[String(value)] || {color: 'default'}).color
      },
      formatTime (value) {
        return value ? new Date(value).toLocaleString() : ''
      }
    }
  }
</script>

<style lang="less" scoped>
  .exercise-status {
    .status-filters {
      display: flex;
      align-items: center;
      margin-bottom: 12px;
    }
    .status-pagination {
      margin-top: 12px;
      text-align: right;
    }
    .detail-meta {
      color: #666;
      margin-bottom: 10px;
      span {
        margin-right: 18px;
      }
    }
    .section-label {
      color: #2d8cf0;
      margin: 14px 0 6px;
    }
    .compile-error pre {
      background: #fff7e6;
      border: 1px solid #ffd591;
      padding: 10px;
      white-space: pre-wrap;
      max-height: 220px;
      overflow: auto;
    }
    .code-block {
      background: #f8f8f9;
      border: 1px solid #e8eaec;
      padding: 10px;
      white-space: pre-wrap;
      max-height: 320px;
      overflow: auto;
      font-family: Consolas, Monaco, monospace;
      font-size: 12px;
    }
    .case-file {
      margin: 0;
      max-height: 120px;
      overflow: auto;
      white-space: pre-wrap;
      font-size: 12px;
    }
    .case-block {
      margin-bottom: 18px;
    }
    .case-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 6px;
    }
    .case-title {
      color: #2d8cf0;
    }
    .case-preview {
      background: #f8f8f9;
      border: 1px solid #e8eaec;
      padding: 10px;
      margin: 0;
      max-height: 220px;
      overflow: auto;
      white-space: pre-wrap;
      font-family: Consolas, Monaco, monospace;
      font-size: 12px;
    }
    .case-loading {
      text-align: center;
      color: #80848f;
      padding: 30px 0;
    }
    .empty {
      color: #80848f;
      text-align: center;
      padding: 20px 0;
    }
  }
</style>
