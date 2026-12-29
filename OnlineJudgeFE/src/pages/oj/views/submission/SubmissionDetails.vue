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
            <span>{{$t('m.Author')}}: {{submission.username}}<user-title :username="submission.username"></user-title></span>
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
    <Col v-if="isAdminRole || submission.can_unshare" :span="20">
      <div class="submission-action-bar">
        <div class="ai-toolbar" v-if="isAdminRole">
          <Button type="primary" class="ai-btn" :loading="aiLoading" @click="runAIDiagnosis">
            <Icon type="ios-lightbulb-outline"></Icon> {{ aiLoading ? 'AI分析中...' : 'AI提示错误原因' }}
          </Button>
          <Dropdown trigger="click" @on-click="selectAIModel">
            <Button type="primary" class="ai-model-btn">{{ aiModel }} <Icon type="arrow-down-b"></Icon></Button>
            <Dropdown-menu slot="list">
              <Dropdown-item v-for="m in aiModels" :key="m.name" :name="m.name">
                {{ m.name }} [{{ m.cost }}AI点/次]
              </Dropdown-item>
            </Dropdown-menu>
          </Dropdown>
          <Dropdown trigger="click" @on-click="selectAIThinking">
            <Button class="ai-thinking-btn">
              <Icon type="ios-gear-outline"></Icon> {{ aiThinking ? '开启思考' : '关闭思考' }} <Icon type="arrow-down-b"></Icon>
            </Button>
            <Dropdown-menu slot="list">
              <Dropdown-item name="off">关闭思考</Dropdown-item>
              <Dropdown-item name="on">开启思考（×1.5 点）</Dropdown-item>
            </Dropdown-menu>
          </Dropdown>
          <Select v-model="aiFeedback" placeholder="请选择" style="width: 130px">
            <Option value="思路正确">思路正确</Option>
            <Option value="思路错误">思路错误</Option>
            <Option value="无法判断">无法判断</Option>
          </Select>
          <span class="ai-points">AI点：{{ aiPointsText }}</span>
        </div>
        <div class="share-area" v-if="submission.can_unshare">
          <Button v-if="submission.shared"
                  type="warning" size="large" @click="shareSubmission(false)">
            {{$t('m.UnShare')}}
          </Button>
          <Button v-else
                  type="primary" size="large" @click="shareSubmission(true)">
            {{$t('m.Share')}}
          </Button>
        </div>
      </div>
    </Col>
    <Col v-if="isAdminRole && aiResult" :span="20">
      <div class="ai-result-card">
        <div class="ai-result-head">
          <span class="ai-result-title"><Icon type="ios-lightbulb-outline"></Icon> AI 错误原因分析</span>
          <span class="ai-result-meta">
            {{ aiResult.model }} · {{ aiResult.thinking ? '开启思考' : '关闭思考' }} ·
            本次消耗 {{ formatCost(aiResult.cost) }} AI点<span v-if="aiResult.note">（{{ aiResult.note }}）</span>
          </span>
        </div>
        <div class="ai-result-body markdown-body" v-html="aiResultHtml"></div>
        <div class="ai-result-tips">
          <p>提示说明：</p>
          <p>1. 服务生成的所有内容均由 AI 模型生成，仅供参考，请注意甄别。</p>
          <p>2. 提示内容仅供学习参考，请根据实际情况自行判断。</p>
        </div>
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
  import {renderMarkdown} from '@/utils/markdown'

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
        caseData: {input: null, output: null},
        aiModels: [
          {name: 'Max', cost: 5},
          {name: 'Pro', cost: 1},
          {name: 'Max_plus', cost: 6},
          {name: 'Coder_plus', cost: 8},
          {name: 'Deep_seek_v4pro', cost: 10}
        ],
        aiModel: 'Pro',
        aiThinking: false,
        aiFeedback: '',
        aiLoading: false,
        aiResult: null,
        aiPoints: 0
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
          this.loadAIDiagnosis()
        }, () => {
          this.loading = false
        })
      },
      loadAIDiagnosis () {
        if (!this.isAdminRole) return
        const id = this.$route.params.id
        if (!id) return
        api.getAIDiagnosis(id).then(res => {
          const data = res.data.data || {}
          if (data.ai_default_model) this.aiModel = data.ai_default_model
          if (data.ai_points !== undefined) this.aiPoints = data.ai_points
          if (data.result) this.aiResult = data.result
        }, () => {})
      },
      selectAIModel (name) {
        this.aiModel = name
      },
      selectAIThinking (mode) {
        this.aiThinking = mode === 'on'
      },
      runAIDiagnosis () {
        if (!this.isAdminRole || this.aiLoading) return
        this.aiLoading = true
        api.createAIDiagnosis({
          submission_id: this.$route.params.id,
          model: this.aiModel,
          thinking: this.aiThinking,
          feedback: this.aiFeedback || ''
        }).then(res => {
          this.aiLoading = false
          const data = res.data.data || {}
          this.aiResult = data
          if (data.ai_points !== undefined) this.aiPoints = data.ai_points
          this.$success('AI 分析完成')
        }, () => {
          this.aiLoading = false
        })
      },
      formatCost (cost) {
        if (cost === undefined || cost === null) return '0'
        const n = Number(cost)
        return n % 1 === 0 ? String(n) : n.toFixed(1)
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
      },
      aiResultHtml () {
        return this.aiResult && this.aiResult.content ? renderMarkdown(this.aiResult.content) : ''
      },
      aiPointsText () {
        return this.formatCost(this.aiPoints)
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

  .submission-action-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin: 12px 10px 0;
  }
  .ai-toolbar {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    flex: 1;
  }
  .ai-btn {
    background-color: #5bc0de;
    border-color: #5bc0de;
    color: #fff;
  }
  .ai-btn:hover {
    background-color: #46b8da;
    border-color: #46b8da;
  }
  .ai-model-btn {
    min-width: 74px;
  }
  .ai-thinking-btn {
    background: #fff;
  }
  .ai-points {
    color: #80848f;
    font-size: 12px;
    margin-left: 4px;
  }
  .share-area {
    flex: none;
    margin-left: auto;
  }
  .ai-result-card {
    margin: 14px 10px 0;
    background: #fff;
    border: 1px solid #e8eaec;
    border-radius: 6px;
    padding: 14px 18px;
  }
  .ai-result-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 10px;
  }
  .ai-result-title {
    font-weight: 600;
    color: #2d8cf0;
    font-size: 15px;
  }
  .ai-result-meta {
    color: #80848f;
    font-size: 12px;
  }
  .ai-result-body {
    font-size: 14px;
    line-height: 1.8;
    color: #333;
    word-break: break-word;
  }
  .ai-result-body /deep/ pre {
    background: #f8f8f9;
    padding: 10px;
    border-radius: 4px;
    overflow: auto;
    white-space: pre-wrap;
    border: 1px solid #eee;
  }
  .ai-result-body /deep/ code {
    background: #f3f3f3;
    padding: 1px 4px;
    border-radius: 3px;
    font-family: Consolas, Monaco, monospace;
  }
  .ai-result-body /deep/ pre code {
    background: transparent;
    padding: 0;
  }
  .ai-result-tips {
    margin-top: 12px;
    color: #80848f;
    font-size: 12px;
    line-height: 1.7;
    border-top: 1px dashed #eee;
    padding-top: 8px;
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
