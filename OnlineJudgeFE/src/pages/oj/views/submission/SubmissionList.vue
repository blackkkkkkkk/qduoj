<template>
  <div class="flex-container">
    <div id="main">
      <Panel shadow>
        <div slot="title">{{title}}</div>
        <div slot="extra">
          <ul class="filter">
            <li>
              <Dropdown @on-click="handleResultChange">
                <span>{{status}}
                  <Icon type="arrow-down-b"></Icon>
                </span>
                <Dropdown-menu slot="list">
                  <Dropdown-item name="">{{$t('m.All')}}</Dropdown-item>
                  <Dropdown-item v-for="status in Object.keys(JUDGE_STATUS)" :key="status" :name="status">
                    {{$t('m.' + JUDGE_STATUS[status].name.replace(/ /g, "_"))}}
                  </Dropdown-item>
                </Dropdown-menu>
              </Dropdown>
            </li>


            <li>
              <i-switch size="large" v-model="formFilter.myself" @on-change="handleQueryChange">
                <span slot="open">{{$t('m.Mine')}}</span>
                <span slot="close">{{$t('m.All')}}</span>
              </i-switch>
            </li>
            <li>
              <Input v-model="formFilter.username" :placeholder="$t('m.Search_Author')" @on-enter="handleQueryChange"/>
            </li>

            <li>
              <Button type="info" icon="refresh" @click="getSubmissions">{{$t('m.Refresh')}}</Button>
            </li>
          </ul>
        </div>
        <Table stripe :disabled-hover="true" :columns="columns" :data="submissions" :loading="loadingTable"></Table>
        <Pagination :total="total" :page-size="limit" @on-change="changeRoute" :current.sync="page"></Pagination>
      </Panel>

      <Panel v-if="showPaperRecords" shadow style="margin-top: 16px">
        <div slot="title">试卷提交记录</div>
        <Table :columns="paperColumns" :data="paperSubmissions" :loading="paperLoading"></Table>
        <Pagination v-if="paperTotal > paperLimit" :total="paperTotal" :page-size="paperLimit"
                    @on-change="onPaperPageChange" :current.sync="paperPage"></Pagination>
      </Panel>
    </div>

    <Modal v-model="paperDetailVisible" :title="'试卷提交详情：' + (paperDetail.title || '')"
           width="900" :footer-hide="true">
      <div class="paper-detail">
        <p class="pd-score">
          得分：<b>{{ paperDetail.score }}</b> / {{ paperDetail.total_score }}
        </p>
        <div v-for="(item, index) in paperDetail.items" :key="item.id" class="pd-item">
          <p class="pd-head">
            <b>{{ index + 1 }}. [{{ typeText(item.question_type) }}]</b>
            <Tag :color="item.correct ? 'green' : 'red'">{{ item.correct ? '答对' : '答错' }}</Tag>
            <span class="pd-got">{{ item.score_got }} / {{ item.score }} 分</span>
          </p>
          <div class="pd-content" v-html="md(item.content)"></div>
          <ul v-if="item.options && item.options.length" class="pd-options">
            <li v-for="opt in item.options" :key="opt.key">
              <span v-html="md(opt.key + '. ' + opt.text)"></span>
            </li>
          </ul>
          <p class="pd-answer">你的答案：{{ answerText((paperDetail.answers || {})[String(item.id)]) }}</p>
          <p class="pd-answer">正确答案：{{ answerText(item.correct_answer) }}</p>
          <p v-if="item.analysis" class="pd-analysis">
            解析：<span v-html="md(item.analysis)"></span>
          </p>
        </div>
      </div>
    </Modal>
  </div>
</template>

<script>
  import { mapGetters } from 'vuex'
  import api from '@oj/api'
  import { JUDGE_STATUS, USER_TYPE } from '@/utils/constants'
  import utils from '@/utils/utils'
  import time from '@/utils/time'
  import { renderMarkdown } from '@/utils/markdown'
  import Pagination from '@/pages/oj/components/Pagination'

  export default {
    name: 'submissionList',
    components: {
      Pagination
    },
    data () {
      return {
        formFilter: {
          myself: false,
          result: '',
          username: ''
        },
        columns: [
          {
            title: this.$i18n.t('m.When'),
            align: 'center',
            width: 195,
            render: (h, params) => {
              return h('span', time.utcToLocal(params.row.create_time))
            }
          },
          {
            title: this.$i18n.t('m.ID'),
            align: 'center',
            render: (h, params) => {
              if (params.row.show_link) {
                return h('span', {
                  style: {
                    color: '#57a3f3',
                    cursor: 'pointer'
                  },
                  on: {
                    click: () => {
                      this.$router.push('/status/' + params.row.id)
                    }
                  }
                }, params.row.id.slice(0, 12))
              } else {
                return h('span', params.row.id.slice(0, 12))
              }
            }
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
            title: this.$i18n.t('m.Problem'),
            align: 'center',
            render: (h, params) => {
              return h('span',
                {
                  style: {
                    color: '#57a3f3',
                    cursor: 'pointer'
                  },
                  on: {
                    click: () => {
                      if (this.contestID) {
                        this.$router.push(
                          {
                            name: 'contest-problem-details',
                            params: {problemID: params.row.problem, contestID: this.contestID}
                          })
                      } else {
                        this.$router.push({name: 'problem-details', params: {problemID: params.row.problem}})
                      }
                    }
                  }
                },
                params.row.problem)
            }
          },
          {
            title: this.$i18n.t('m.Time'),
            align: 'center',
            render: (h, params) => {
              return h('span', utils.submissionTimeFormat(params.row.statistic_info.time_cost))
            }
          },
          {
            title: this.$i18n.t('m.Memory'),
            align: 'center',
            render: (h, params) => {
              return h('span', utils.submissionMemoryFormat(params.row.statistic_info.memory_cost))
            }
          },
          {
            title: this.$i18n.t('m.Language'),
            align: 'center',
            key: 'language'
          },
          {
            title: this.$i18n.t('m.Author'),
            align: 'center',
            width: 210,
            render: (h, params) => {
              return h('span', {style: {whiteSpace: 'nowrap'}}, [h('a', {
                style: {
                  'display': 'inline-block',
                  'max-width': '150px'
                },
                on: {
                  click: () => {
                    this.$router.push(
                      {
                        name: 'user-home',
                        query: {username: params.row.username}
                      })
                  }
                }
              }, params.row.username), h('UserTitle', {props: {username: params.row.username}})])
            }
          }
        ],
        loadingTable: false,
        submissions: [],
        total: 30,
        limit: 12,
        page: 1,
        contestID: '',
        problemID: '',
        routeName: '',
        JUDGE_STATUS: '',
        rejudge_column: false,
        paperSubmissions: [],
        paperLoading: false,
        paperTotal: 0,
        paperLimit: 10,
        paperPage: 1,
        paperColumns: [
          {
            title: '提交时间',
            align: 'center',
            width: 200,
            render: (h, params) => h('span', time.utcToLocal(params.row.create_time))
          },
          {
            title: '用户',
            align: 'center',
            width: 210,
            render: (h, params) => h('span', [
              params.row.username + (params.row.real_name ? '（' + params.row.real_name + '）' : ''),
              h('UserTitle', {props: {username: params.row.username}})
            ])
          },
          {
            title: '试卷',
            align: 'center',
            render: (h, params) => h('span', params.row.title)
          },
          {
            title: '得分',
            align: 'center',
            width: 140,
            render: (h, params) => h('span', params.row.score + ' / ' + params.row.total_score)
          },
          {
            title: '操作',
            align: 'center',
            width: 100,
            render: (h, params) => h('Button', {
              props: {size: 'small'},
              on: {click: () => this.openPaperDetail(params.row)}
            }, '查看')
          }
        ],
        paperDetailVisible: false,
        paperDetail: {}
      }
    },
    computed: {
      showPaperRecords () {
        const isAdmin = this.$store.getters.isAdminRole || this.$store.getters.isSuperAdmin
        const inContest = !!this.contestID || !!this.$route.query.contest_id
        return isAdmin && !inContest
      }
    },
    mounted () {
      this.init()
      this.loadPaperSubmissions()
      this.JUDGE_STATUS = Object.assign({}, JUDGE_STATUS)
      // 去除submitting的状态 和 两个
      delete this.JUDGE_STATUS['9']
      delete this.JUDGE_STATUS['2']
    },
    methods: {
      init () {
        this.contestID = this.$route.params.contestID
        let query = this.$route.query
        this.problemID = query.problemID
        this.formFilter.myself = query.myself === '1'
        this.formFilter.result = query.result || ''
        this.formFilter.username = query.username || ''
        this.page = parseInt(query.page) || 1
        if (this.page < 1) {
          this.page = 1
        }
        this.routeName = this.$route.name
        this.getSubmissions()
      },
      buildQuery () {
        return {
          myself: this.formFilter.myself === true ? '1' : '0',
          result: this.formFilter.result,
          username: this.formFilter.username,
          page: this.page
        }
      },
      getSubmissions () {
        let params = this.buildQuery()
        params.contest_id = this.contestID
        params.problem_id = this.problemID
        let offset = (this.page - 1) * this.limit
        let func = this.contestID ? 'getContestSubmissionList' : 'getSubmissionList'
        this.loadingTable = true
        api[func](offset, this.limit, params).then(res => {
          let data = res.data.data
          for (let v of data.results) {
            v.loading = false
          }
          this.adjustRejudgeColumn()
          this.loadingTable = false
          this.submissions = data.results
          this.total = data.total
        }).catch(() => {
          this.loadingTable = false
        })
      },
      loadPaperSubmissions (page) {
        if (page) {
          this.paperPage = page
        }
        this.paperLoading = true
        api.getMyPaperSubmissions({
          offset: (this.paperPage - 1) * this.paperLimit,
          limit: this.paperLimit
        }).then(res => {
          this.paperLoading = false
          const data = res.data.data || {}
          this.paperSubmissions = data.results || []
          this.paperTotal = data.total || 0
        }, () => {
          this.paperLoading = false
        })
      },
      onPaperPageChange (page) {
        this.loadPaperSubmissions(page)
      },
      openPaperDetail (row) {
        api.getPaperSubmissionDetail(row.id).then(res => {
          this.paperDetail = res.data.data || {}
          this.paperDetailVisible = true
        }, () => {})
      },
      md (text) {
        return renderMarkdown(text)
      },
      typeText (type) {
        return {single: '单选', multiple: '多选', judge: '判断', fill: '填空'}[type] || type
      },
      answerText (value) {
        if (value === true) return '正确'
        if (value === false) return '错误'
        if (Array.isArray(value)) return value.join('、')
        if (value === null || value === undefined || value === '') return '未作答'
        return String(value)
      },
      // 改变route， 通过监听route变化请求数据，这样可以产生route history， 用户返回时就会保存之前的状态
      changeRoute () {
        let query = utils.filterEmptyValue(this.buildQuery())
        query.contestID = this.contestID
        query.problemID = this.problemID
        let routeName = query.contestID ? 'contest-submission-list' : 'submission-list'
        this.$router.push({
          name: routeName,
          query: utils.filterEmptyValue(query)
        })
      },
      goRoute (route) {
        this.$router.push(route)
      },
      adjustRejudgeColumn () {
        if (!this.rejudgeColumnVisible || this.rejudge_column) {
          return
        }
        const judgeColumn = {
          title: this.$i18n.t('m.Option'),
          fixed: 'right',
          align: 'center',
          width: 130,
          render: (h, params) => {
            return h('Button', {
              props: {
                type: 'primary',
                size: 'small',
                loading: params.row.loading
              },
              on: {
                click: () => {
                  this.handleRejudge(params.row.id, params.index)
                }
              }
            }, this.$i18n.t('m.Rejudge'))
          }
        }
        this.columns.push(judgeColumn)
        this.rejudge_column = true
      },
      handleResultChange (status) {
        this.page = 1
        this.formFilter.result = status
        this.changeRoute()
      },
      handleQueryChange () {
        this.page = 1
        this.changeRoute()
      },
      handleRejudge (id, index) {
        this.submissions[index].loading = true
        api.submissionRejudge(id).then(res => {
          this.submissions[index].loading = false
          this.$success('Succeeded')
          this.getSubmissions()
        }, () => {
          this.submissions[index].loading = false
        })
      }
    },
    computed: {
      ...mapGetters(['isAuthenticated', 'user']),
      title () {
        if (!this.contestID) {
          return this.$i18n.t('m.Status')
        } else if (this.problemID) {
          return this.$i18n.t('m.Problem_Submissions')
        } else {
          return this.$i18n.t('m.Submissions')
        }
      },
      status () {
        return this.formFilter.result === '' ? this.$i18n.t('m.Status') : this.$i18n.t('m.' + JUDGE_STATUS[this.formFilter.result].name.replace(/ /g, '_'))
      },
      rejudgeColumnVisible () {
        return !this.contestID && this.user.admin_type === USER_TYPE.SUPER_ADMIN
      }
    },
    watch: {
      '$route' (newVal, oldVal) {
        if (newVal !== oldVal) {
          this.init()
        }
      },
      'rejudgeColumnVisible' () {
        this.adjustRejudgeColumn()
      },
      'isAuthenticated' () {
        this.init()
      }
    }
  }
</script>

<style scoped lang="less">
  .ivu-btn-text {
    color: #57a3f3;
  }

  .paper-detail {
    max-height: 70vh;
    overflow-y: auto;
    .pd-score {
      font-size: 15px;
      color: #333;
      margin-bottom: 12px;
    }
    .pd-item {
      border-top: 1px solid #eee;
      padding: 12px 0;
      .pd-head {
        margin-bottom: 6px;
      }
      .pd-got {
        color: #ff9900;
        margin-left: 8px;
      }
      .pd-content {
        margin-bottom: 6px;
        font-size: 14px;
      }
      .pd-options {
        margin: 4px 0 8px;
        padding-left: 22px;
        color: #444;
      }
      .pd-answer {
        color: #2d8cf0;
        margin: 2px 0;
      }
      .pd-analysis {
        color: #80848f;
        margin-top: 4px;
      }
      /deep/ img {
        max-width: 100%;
        height: auto;
      }
    }
  }
  .flex-container {
    #main {
      flex: auto;
      margin-right: 18px;
      .filter {
        margin-right: -10px;
      }
    }
    #contest-menu {
      flex: none;
      width: 210px;
    }
  }
</style>
