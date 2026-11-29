<template>
  <div>
  <Row type="flex" justify="space-around">
    <Col :span="20" id="status">
      <Alert :type="status.type" showIcon>
        <span class="title">{{$t('m.' + status.statusName.replace(/ /g, "_"))}}</span>
        <div slot="desc" class="content">
          <template v-if="isCE">
            <pre>{{submission.statistic_info.err_info}}</pre>
          </template>
          <template v-else>
            <span>{{$t('m.Time')}}: {{submission.statistic_info.time_cost | submissionTime}}</span>
            <span>{{$t('m.Memory')}}: {{submission.statistic_info.memory_cost | submissionMemory}}</span>
            <span>{{$t('m.Lang')}}: {{submission.language}}</span>
            <span>{{$t('m.Author')}}: {{submission.username}}</span>
          </template>
        </div>
      </Alert>
    </Col>

    <!--后台返info就显示出来， 权限控制放后台 -->
    <Col v-if="submission.info && !isCE" :span="20">
      <Table stripe :loading="loading" :disabled-hover="true" :columns="tableColumns" :data="submission.info.data"></Table>
    </Col>

    <Col :span="20">
      <Highlight :code="submission.code" :language="submission.language" :border-color="status.color"></Highlight>
    </Col>
    <Col v-if="submission.can_unshare" :span="20">
      <div id="share-btn">
        <Button v-if="submission.shared"
                type="warning" size="large" @click="shareSubmission(false)">
          {{$t('m.UnShare')}}
        </Button>
        <Button v-else
                type="primary" size="large" @click="shareSubmission(true)">
          {{$t('m.Share')}}
        </Button>
      </div>
    </Col>
  </Row>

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
  import {JUDGE_STATUS} from '@/utils/constants'
  import utils from '@/utils/utils'
  import Highlight from '@/pages/oj/components/Highlight'

  export default {
    name: 'submissionDetails',
    components: {
      Highlight
    },
    data () {
      return {
        columns: [
          {
            title: this.$i18n.t('m.ID'),
            align: 'center',
            type: 'index'
          },
          {
            title: this.$i18n.t('m.Status'),
            align: 'center',
            render: (h, params) => {
              return h('Tag', {
                props: {
                  color: JUDGE_STATUS[params.row.result].color
                }
              }, this.$i18n.t('m.' + JUDGE_STATUS[params.row.result].name.replace(/ /g, '_')))
            }
          },
          {
            title: this.$i18n.t('m.Memory'),
            align: 'center',
            render: (h, params) => {
              return h('span', utils.submissionMemoryFormat(params.row.memory))
            }
          },
          {
            title: this.$i18n.t('m.Time'),
            align: 'center',
            render: (h, params) => {
              return h('span', utils.submissionTimeFormat(params.row.cpu_time))
            }
          }
        ],
        submission: {
          result: '0',
          code: '',
          info: {
            data: []
          },
          statistic_info: {
            time_cost: '',
            memory_cost: ''
          }
        },
        isConcat: false,
        loading: false,
        canViewCase: false,
        caseVisible: false,
        caseIndex: '',
        caseLoading: false,
        caseData: {input: null, output: null}
      }
    },
    mounted () {
      this.getSubmission()
    },
    methods: {
      getSubmission () {
        this.loading = true
        api.getSubmission(this.$route.params.id).then(res => {
          this.loading = false
          let data = res.data.data
          if (data.info && data.info.data && !this.isConcat) {
            // score exist means the submission is OI problem submission
            if (data.info.data[0].score !== undefined) {
              this.isConcat = true
              const scoreColumn = {
                title: this.$i18n.t('m.Score'),
                align: 'center',
                key: 'score'
              }
              this.columns.push(scoreColumn)
              this.loadingTable = false
            }
            if (this.isAdminRole) {
              this.isConcat = true
              const adminColumn = [
                {
                  title: this.$i18n.t('m.Real_Time'),
                  align: 'center',
                  render: (h, params) => {
                    return h('span', utils.submissionTimeFormat(params.row.real_time))
                  }
                },
                {
                  title: this.$i18n.t('m.Signal'),
                  align: 'center',
                  key: 'signal'
                }
              ]
              this.columns = this.columns.concat(adminColumn)
            }
          }
          this.submission = data
          this.canViewCase = !!data.can_view_test_case
        }, () => {
          this.loading = false
        })
      },
      shareSubmission (shared) {
        let data = {id: this.submission.id, shared: shared}
        api.updateSubmission(data).then(res => {
          this.getSubmission()
          this.$success(this.$i18n.t('m.Succeeded'))
        }, () => {
        })
      },
      viewCase (row) {
        this.caseIndex = row.test_case
        this.caseData = {input: null, output: null}
        this.caseVisible = true
        this.caseLoading = true
        api.getSubmissionCase(this.submission.id, row.test_case).then(res => {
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
        const url = '/api/submission/case?id=' + this.submission.id +
          '&test_case=' + this.caseIndex + '&kind=' + kind + '&download=1'
        window.open(url, '_blank')
      }
    },
    computed: {
      tableColumns () {
        const cols = this.columns.slice()
        if (this.canViewCase) {
          cols.push({
            title: '操作',
            align: 'center',
            width: 90,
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
        return cols
      },
      status () {
        return {
          type: JUDGE_STATUS[this.submission.result].type,
          statusName: JUDGE_STATUS[this.submission.result].name,
          color: JUDGE_STATUS[this.submission.result].color
        }
      },
      isCE () {
        return this.submission.result === -2
      },
      isAdminRole () {
        return this.$store.getters.isAdminRole
      }
    }
  }
</script>

<style scoped lang="less">
  #status {
    .title {
      font-size: 20px;
    }
    .content {
      margin-top: 10px;
      font-size: 14px;
      span {
        margin-right: 10px;
      }
      pre {
        white-space: pre-wrap;
        word-wrap: break-word;
        word-break: break-all;
      }
    }
  }

  .admin-info {
    margin: 5px 0;
    &-content {
      font-size: 16px;
      padding: 10px;
    }
  }

  #share-btn {
    float: right;
    margin-top: 5px;
    margin-right: 10px;
  }

  pre {
    border: none;
    background: none;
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
</style>
