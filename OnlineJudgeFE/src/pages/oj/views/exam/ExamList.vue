<template>
  <div class="flex-container">
    <div id="main">
      <Panel shadow>
        <div slot="title">考试中心</div>
        <div slot="extra">
          <Input v-model="keyword" placeholder="搜索试卷" style="width: 200px" @on-enter="loadPapers"/>
          <Button icon="ios-search" style="margin-left: 8px" @click="loadPapers">搜索</Button>
        </div>
        <p class="hint">试卷由教师上传，可自由选择作答（不限次数、不限时间）。</p>
        <Table :columns="columns" :data="pagedPapers" border></Table>
        <div class="exam-pager">
          <Page :total="papers.length" :current="page" :page-size="pageSize"
                :page-size-opts="[10, 20, 30, 50, 100]" show-total show-sizer
                @on-change="onPageChange" @on-page-size-change="onPageSizeChange"/>
        </div>

        <Modal v-model="recordsVisible" :title="'考试记录：' + (currentPaper.title || '')"
               width="560" :footer-hide="true">
          <Table :columns="recordColumns" :data="records" :loading="recordsLoading"></Table>
          <div v-if="!recordsLoading && !records.length" class="empty">还没有考试记录，快去作答吧</div>
        </Modal>

        <Modal v-model="recordDetailVisible" :title="'考试详情：' + (currentPaper.title || '')"
               width="880" :footer-hide="true">
          <div class="record-detail">
            <p class="rd-score">本次得分：<b>{{ currentRecord.score }}</b> / {{ currentRecord.total_score }}</p>
            <div v-for="(q, index) in recordQuestions" :key="q.id" class="rd-item">
              <p class="rd-head">
                <b>{{ index + 1 }}. [{{ typeText(q.question_type) }}]</b>
                <Tag :color="correctInfo(q.id).correct ? 'green' : 'red'">
                  {{ correctInfo(q.id).correct ? '答对' : '答错' }}
                </Tag>
                <span class="rd-got">{{ correctInfo(q.id).score }} / {{ q.score }} 分</span>
              </p>
              <div class="rd-content markdown-body" v-html="q.content"></div>
              <ul v-if="q.options && q.options.length" class="rd-options">
                <li v-for="(opt, oi) in q.options" :key="oi">
                  <span>{{ optionText(opt) }}</span>
                </li>
              </ul>
              <p class="rd-answer">你的答案：{{ answerText((currentRecord.answers || {})[String(q.id)]) }}</p>
              <p class="rd-answer">正确答案：{{ answerText(q.answer) }}</p>
              <p v-if="q.analysis" class="rd-analysis">解析：{{ q.analysis }}</p>
            </div>
          </div>
        </Modal>
      </Panel>
    </div>
  </div>
</template>

<script>
  import api from '@oj/api'
  import time from '@/utils/time'

  export default {
    name: 'ExamList',
    data () {
      return {
        papers: [],
        keyword: '',
        page: 1,
        pageSize: 30,
        currentPaper: {},
        recordsVisible: false,
        recordsLoading: false,
        records: [],
        recordColumns: [
          {title: '提交时间', render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '得分', width: 120, render: (h, params) => h('span', params.row.score + ' / ' + params.row.total_score)},
          {title: '操作', width: 100, render: (h, params) => h('Button', {
            props: {type: 'primary', size: 'small'},
            on: {click: () => this.openRecordDetail(params.row)}
          }, '查看')}
        ],
        recordDetailVisible: false,
        currentRecord: {},
        recordQuestions: [],
        columns: [
          {title: '考号', width: 90, key: 'id'},
          {
            title: '名称',
            render: (h, params) => h('a', {
              on: {click: () => this.doPaper(params.row)}
            }, params.row.title)
          },
          {
            title: '时长',
            width: 100,
            render: (h, params) => h('span', params.row.duration ? params.row.duration + ' 分钟' : '-')
          },
          {
            title: '开始时间',
            width: 175,
            render: (h, params) => h('span', this.formatTime(params.row.start_time) || '-')
          },
          {
            title: '结束时间',
            width: 175,
            render: (h, params) => h('span', this.formatTime(params.row.end_time) || '-')
          },
          {
            title: '状态',
            width: 200,
            render: (h, params) => h('div', [
              h('Button', {
                props: {type: 'success', size: 'small'},
                on: {click: () => this.doPaper(params.row)}
              }, '开始考试'),
              h('Button', {
                props: {type: 'primary', size: 'small'},
                style: {marginLeft: '6px'},
                on: {click: () => this.openRecords(params.row)}
              }, '考试记录')
            ])
          },
          {
            title: '操作',
            width: 90,
            render: (h, params) => h('Button', {
              props: {type: 'primary', size: 'small', icon: 'ios-search'},
              on: {click: () => this.doPaper(params.row)}
            })
          }
        ]
      }
    },
    computed: {
      pagedPapers () {
        const start = (this.page - 1) * this.pageSize
        return this.papers.slice(start, start + this.pageSize)
      }
    },
    mounted () {
      this.loadPapers()
    },
    methods: {
      loadPapers () {
        this.page = 1
        api.getFreePapers({keyword: this.keyword || undefined}).then(res => {
          this.papers = res.data.data || []
          this.page = 1
        }, () => {})
      },
      onPageChange (page) {
        this.page = page
      },
      onPageSizeChange (pageSize) {
        this.pageSize = pageSize
        this.page = 1
      },
      formatTime (value) {
        if (!value) return ''
        let text = time.utcToLocal(value)
        let m = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2}):(\d{2})$/.exec(text)
        if (m) {
          return `${m[1].slice(2)}/${m[2]}/${m[3]} ${m[4]}:${m[5]}:${m[6]}`
        }
        return text || ''
      },
      doPaper (row) {
        this.$router.push({path: '/class/paper/' + row.id})
      },
      openRecordDetail (row) {
        this.currentRecord = row
        this.recordDetailVisible = true
      },
      answerText (value) {
        if (value === undefined || value === null || value === '') {
          return '未作答'
        }
        if (Array.isArray(value)) {
          return value.length ? value.join('、') : '未作答'
        }
        if (typeof value === 'boolean') {
          return value ? '对' : '错'
        }
        return String(value)
      },
      optionText (opt) {
        if (typeof opt === 'string') {
          return opt
        }
        return (opt.key ? opt.key + '. ' : '') + (opt.text || '')
      },
      typeText (type) {
        const map = {single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题'}
        return map[type] || '题目'
      },
      correctInfo (questionId) {
        const item = (this.currentRecord.detail || []).find(
          d => String(d.question_id) === String(questionId))
        return item || {correct: false, score: 0}
      },
      openRecords (row) {
        this.currentPaper = row
        this.recordsVisible = true
        this.recordsLoading = true
        api.getPaperRecords(row.id).then(res => {
          this.recordsLoading = false
          let data = res.data.data || {}
          this.records = data.results || []
          this.recordQuestions = data.questions || []
        }, () => {
          this.recordsLoading = false
        })
      }
    }
  }
</script>

<style scoped lang="less">
  #main {
    flex: auto;
  }
  .hint {
    color: #80848f;
    font-size: 12px;
    margin-bottom: 12px;
  }
  .exam-pager {
    margin-top: 16px;
    text-align: right;
  }
  .empty {
    text-align: center;
    color: #999;
    padding: 30px 0;
  }
  .record-detail {
    max-height: 70vh;
    overflow-y: auto;
  }
  .rd-score {
    font-size: 15px;
    margin-bottom: 12px;
  }
  .rd-item {
    border-top: 1px solid #eee;
    padding: 12px 0;
  }
  .rd-head {
    margin-bottom: 6px;
  }
  .rd-got {
    color: #ff9900;
    margin-left: 8px;
  }
  .rd-content {
    margin-bottom: 6px;
    font-size: 14px;
  }
  .rd-options {
    margin: 4px 0 8px;
    padding-left: 22px;
    color: #444;
  }
  .rd-answer {
    color: #2d8cf0;
    margin: 2px 0;
  }
  .rd-analysis {
    color: #80848f;
    margin-top: 4px;
  }
</style>
