<template>
  <div class="flex-container">
    <div id="problem-main">
      <!--problem main-->
      <Panel :padding="40" shadow>
        <div slot="title">{{problem.title}}</div>
        <div id="problem-content" class="markdown-body" v-katex>
          <p class="title">{{$t('m.Description')}}</p>
          <p class="content" v-html="renderContent(problem.description)"></p>
          <!-- {{$t('m.music')}} -->
          <p class="title">{{$t('m.Input')}} <span v-if="problem.io_mode.io_mode=='File IO'">({{$t('m.FromFile')}}: {{ problem.io_mode.input }})</span></p>
          <p class="content" v-html="renderContent(problem.input_description)"></p>

          <p class="title">{{$t('m.Output')}} <span v-if="problem.io_mode.io_mode=='File IO'">({{$t('m.ToFile')}}: {{ problem.io_mode.output }})</span></p>
          <p class="content" v-html="renderContent(problem.output_description)"></p>

          <div v-for="(sample, index) of problem.samples" :key="index">
            <div class="flex-container sample">
              <div class="sample-input">
                <p class="title">{{$t('m.Sample_Input')}} {{index + 1}}
                  <a class="copy"
                     v-clipboard:copy="sample.input"
                     v-clipboard:success="onCopy"
                     v-clipboard:error="onCopyError">
                    <Icon type="clipboard"></Icon>
                  </a>
                </p>
                <pre>{{sample.input}}</pre>
              </div>
              <div class="sample-output">
                <p class="title">{{$t('m.Sample_Output')}} {{index + 1}}</p>
                <pre>{{sample.output}}</pre>
              </div>
            </div>
          </div>

          <div v-if="problem.hint">
            <p class="title">{{$t('m.Hint')}}</p>
            <Card dis-hover>
              <div class="content" v-html="renderContent(problem.hint)"></div>
            </Card>
          </div>

          <div v-if="problem.source">
            <p class="title">{{$t('m.Source')}}</p>
            <p class="content">{{problem.source}}</p>
          </div>

        </div>
      </Panel>
      <!--problem main end-->
      <Card :padding="20" id="submit-code" dis-hover>
        <CodeMirror :value.sync="code"
                    :languages="problem.languages"
                    :language="language"
                    :theme="theme"
                    @resetCode="onResetToTemplate"
                    @changeTheme="onChangeTheme"
                    @changeLang="onChangeLang"></CodeMirror>
        <Row type="flex" justify="space-between">
          <Col :span="10">
            <div class="status" v-if="statusVisible">
              <template v-if="!this.contestID || (this.contestID && OIContestRealTimePermission)">
                <span>{{$t('m.Status')}}</span>
                <Tag type="dot" :color="submissionStatus.color" @click.native="handleRoute('/status/'+submissionId)">
                  {{$t('m.' + submissionStatus.text.replace(/ /g, "_"))}}
                </Tag>
              </template>
              <template v-else-if="this.contestID && !OIContestRealTimePermission">
                <Alert type="success" show-icon>{{$t('m.Submitted_successfully')}}</Alert>
              </template>
            </div>
            <div v-else-if="problem.my_status === 0">
              <Alert type="success" show-icon>{{$t('m.You_have_solved_the_problem')}}</Alert>
            </div>
            <div v-else-if="this.contestID && !OIContestRealTimePermission && submissionExists">
              <Alert type="success" show-icon>{{$t('m.You_have_submitted_a_solution')}}</Alert>
            </div>
            <div v-if="contestEnded">
              <Alert type="warning" show-icon>{{$t('m.Contest_has_ended')}}</Alert>
            </div>
          </Col>

          <Col :span="12">
            <template v-if="captchaRequired">
              <div class="captcha-container">
                <Tooltip v-if="captchaRequired" content="Click to refresh" placement="top">
                  <img :src="captchaSrc" @click="getCaptchaSrc"/>
                </Tooltip>
                <Input v-model="captchaCode" class="captcha-code"/>
              </div>
            </template>
            <Button type="warning" icon="edit" :loading="submitting" @click="submitCode"
                    :disabled="problemSubmitDisabled || submitted"
                    class="fl-right">
              <span v-if="submitting">{{$t('m.Submitting')}}</span>
              <span v-else>{{$t('m.Submit')}}</span>
            </Button>
          </Col>
        </Row>
      </Card>
    </div>

    <div id="right-column">
      <VerticalMenu @on-click="handleRoute">
        <template v-if="this.contestID">
          <VerticalMenu-item :route="{name: 'contest-problem-list', params: {contestID: contestID}}">
            <Icon type="ios-photos"></Icon>
            {{$t('m.Problems')}}
          </VerticalMenu-item>

          <VerticalMenu-item :route="{name: 'contest-announcement-list', params: {contestID: contestID}}">
            <Icon type="chatbubble-working"></Icon>
            {{$t('m.Announcements')}}
          </VerticalMenu-item>
        </template>

        <VerticalMenu-item v-if="!this.contestID || OIContestRealTimePermission" :route="submissionRoute">
          <Icon type="navicon-round"></Icon>
           {{$t('m.Submissions')}}
        </VerticalMenu-item>

        <VerticalMenu-item v-if="!this.contestID"
                           :route="{name: 'problem-solutions', params: {problemID: problemID}}">
          <Icon type="ios-paper"></Icon>
          题解
        </VerticalMenu-item>

        <template v-if="this.contestID">
          <VerticalMenu-item v-if="!this.contestID || OIContestRealTimePermission"
                             :route="{name: 'contest-rank', params: {contestID: contestID}}">
            <Icon type="stats-bars"></Icon>
            {{$t('m.Rankings')}}
          </VerticalMenu-item>
          <VerticalMenu-item :route="{name: 'contest-details', params: {contestID: contestID}}">
            <Icon type="home"></Icon>
            {{$t('m.View_Contest')}}
          </VerticalMenu-item>
        </template>
      </VerticalMenu>

      <Card id="info">
        <div slot="title" class="header">
          <Icon type="information-circled"></Icon>
          <span class="card-title">{{$t('m.Information')}}</span>
        </div>
        <ul>
          <li><p>ID</p>
            <p>{{problem._id}}</p></li>
          <li>
            <p>{{$t('m.Time_Limit')}}</p>
            <p>{{problem.time_limit}}MS</p></li>
          <li>
            <p>{{$t('m.Memory_Limit')}}</p>
            <p>{{problem.memory_limit}}MB</p></li>
          <li>
          <li>
            <p>{{$t('m.IOMode')}}</p>
            <p>{{problem.io_mode.io_mode}}</p>
          </li>
          <li>
            <p>{{$t('m.Created')}}</p>
            <p>{{problem.created_by.username}}</p></li>
          <li v-if="problem.difficulty">
            <p>{{$t('m.Level')}}</p>
            <p>{{problem.difficulty}}</p></li>
          <li v-if="problem.total_score">
            <p>{{$t('m.Score')}}</p>
            <p>{{problem.total_score}}</p>
          </li>
          <li>
            <p>{{$t('m.Tags')}}</p>
            <p>
              <Poptip trigger="hover" placement="left-end">
                <a>{{$t('m.Show')}}</a>
                <div slot="content">
                  <Tag v-for="tag in problem.tags" :key="tag">{{tag}}</Tag>
                </div>
              </Poptip>
            </p>
          </li>
        </ul>
      </Card>

      <Card id="pieChart" :padding="0" v-if="!this.contestID || OIContestRealTimePermission">
        <div slot="title">
          <Icon type="ios-analytics"></Icon>
          <span class="card-title">{{$t('m.Statistic')}}</span>
          <Button type="ghost" size="small" id="detail" @click="graphVisible = !graphVisible">Details</Button>
        </div>
        <div class="echarts">
          <ECharts :options="pie"></ECharts>
        </div>
      </Card>
    </div>

    <Modal v-model="graphVisible">
      <div id="pieChart-detail">
        <ECharts :options="largePie" :initOptions="largePieInitOpts"></ECharts>
      </div>
      <div slot="footer">
        <Button type="ghost" @click="graphVisible=false">{{$t('m.Close')}}</Button>
      </div>
    </Modal>

    <Modal
      v-model="resultModalVisible"
      class-name="judge-result-modal"
      :closable="false"
      :mask-closable="false"
      :footer-hide="true"
      width="440">
      <div class="jr-card" :class="'jr-card-' + resultTone">
        <div class="jr-pill" :class="'jr-pill-' + resultTone">{{ resultBadge }}</div>

        <div class="jr-emblem" :class="'jr-emblem-' + resultTone">
          <img v-if="userAvatar" class="jr-avatar" :src="userAvatar" alt="avatar"/>
          <Icon v-else :type="resultIcon" size="42" :color="resultIconColor"/>
        </div>

        <h2 class="jr-big-title">{{ resultTitle }}</h2>
        <p class="jr-big-sub">{{ resultSubtitle }}</p>

        <div class="jr-coin-pill" v-if="resultCoin > 0">
          <span class="jr-coin-dot"></span>
          <span class="jr-coin-text">+{{ resultCoin }} 金币</span>
        </div>

        <div class="jr-line">
          <span>时间 {{ resultTime }}</span>
          <span class="jr-dot">·</span>
          <span>内存 {{ resultMemory }}</span>
          <template v-if="resultScore !== null">
            <span class="jr-dot">·</span>
            <span>得分 {{ resultScore }}</span>
          </template>
        </div>

        <div class="jr-err" v-if="resultErr">
          <span class="jr-err-title">详细信息</span>
          <pre>{{ resultErr }}</pre>
        </div>

        <Button class="jr-next-btn" type="primary" @click="resultModalVisible = false">继续做题</Button>
        <Button class="jr-detail-btn" type="text" @click="goSubmissionDetail">查看提交详情</Button>
      </div>
    </Modal>

    <canvas v-show="fireworksActive" ref="fireworksCanvas" class="fireworks-canvas"></canvas>
  </div>
</template>

<script>
  import {mapGetters, mapActions} from 'vuex'
  import {types} from '../../../../store'
  import CodeMirror from '@oj/components/CodeMirror.vue'
  import storage from '@/utils/storage'
  import {FormMixin} from '@oj/components/mixins'
  import {JUDGE_STATUS, CONTEST_STATUS, buildProblemCodeKey} from '@/utils/constants'
  import api from '@oj/api'
  import utils from '@/utils/utils'
  import {renderMarkdown} from '@/utils/markdown'
  import {pie, largePie} from './chartData'

  // 只显示这些状态的图形占用
  const filtedStatus = ['-1', '-2', '0', '1', '2', '3', '4', '8']

  export default {
    name: 'Problem',
    components: {
      CodeMirror
    },
    mixins: [FormMixin],
    data () {
      return {
        statusVisible: false,
        captchaRequired: false,
        graphVisible: false,
        resultModalVisible: false,
        fireworksActive: false,
        fireworksRaf: null,
        resultDetail: {},
        submissionExists: false,
        captchaCode: '',
        captchaSrc: '',
        contestID: '',
        problemID: '',
        submitting: false,
        code: '',
        language: 'C++',
        exerciseId: undefined,
        theme: 'solarized',
        submissionId: '',
        submitted: false,
        result: {
          result: 9
        },
        problem: {
          title: '',
          description: '',
          hint: '',
          my_status: '',
          template: {},
          languages: [],
          created_by: {
            username: ''
          },
          tags: [],
          io_mode: {'io_mode': 'Standard IO'}
        },
        pie: pie,
        largePie: largePie,
        // echarts 无法获取隐藏dom的大小，需手动指定
        largePieInitOpts: {
          width: '500',
          height: '480'
        }
      }
    },
    beforeRouteEnter (to, from, next) {
      let problemCode = storage.get(buildProblemCodeKey(to.params.problemID, to.params.contestID))
      if (problemCode) {
        next(vm => {
          vm.language = problemCode.language
          vm.code = problemCode.code
          vm.theme = problemCode.theme
        })
      } else {
        next()
      }
    },
    beforeDestroy () {
      this.stopFireworks()
      if (this.refreshStatus) {
        clearTimeout(this.refreshStatus)
      }
    },
    mounted () {
      this.$store.commit(types.CHANGE_CONTEST_ITEM_VISIBLE, {menu: false})
      this.init()
    },
    methods: {
      ...mapActions(['changeDomTitle']),
      renderContent (text) {
        if (!text) return ''
        if (this.problem.content_format === 'markdown') {
          return renderMarkdown(this.unescapeHtml(text))
        }
        return text
      },
      unescapeHtml (text) {
        return text
          .replace(/&lt;/g, '<')
          .replace(/&gt;/g, '>')
          .replace(/&quot;/g, '"')
          .replace(/&#39;/g, "'")
          .replace(/&amp;/g, '&')
      },
      init () {
        this.$Loading.start()
        this.contestID = this.$route.params.contestID
        this.problemID = this.$route.params.problemID
        this.exerciseId = this.$route.query.exercise_id || undefined
        let func = this.$route.name === 'problem-details' ? 'getProblem' : 'getContestProblem'
        api[func](this.problemID, this.contestID).then(res => {
          this.$Loading.finish()
          let problem = res.data.data
          this.changeDomTitle({title: problem.title})
          api.submissionExists(problem.id).then(res => {
            this.submissionExists = res.data.data
          })
          problem.languages = problem.languages.sort()
          this.problem = problem
          this.$nextTick(() => {
            document.querySelectorAll('#problem-content img').forEach(img => {
              img.setAttribute('loading', 'lazy')
            })
          })
          if (problem.statistic_info) {
            this.changePie(problem)
          }

          // 在beforeRouteEnter中修改了, 说明本地有code，无需加载template
          if (this.code !== '') {
            return
          }
          // try to load problem template, default to C++ when available
          this.language = this.problem.languages.indexOf('C++') !== -1
            ? 'C++' : this.problem.languages[0]
          let template = this.problem.template
          if (template && template[this.language]) {
            this.code = template[this.language]
          }
        }, () => {
          this.$Loading.error()
        })
      },
      changePie (problemData) {
        // 只显示特定的一些状态
        for (let k in problemData.statistic_info) {
          if (filtedStatus.indexOf(k) === -1) {
            delete problemData.statistic_info[k]
          }
        }
        let acNum = problemData.accepted_number
        let data = [
          {name: 'WA', value: problemData.submission_number - acNum},
          {name: 'AC', value: acNum}
        ]
        this.pie.series[0].data = data
        // 只把大图的AC selected下，这里需要做一下deepcopy
        let data2 = JSON.parse(JSON.stringify(data))
        data2[1].selected = true
        this.largePie.series[1].data = data2

        // 根据结果设置legend,没有提交过的legend不显示
        let legend = Object.keys(problemData.statistic_info).map(ele => JUDGE_STATUS[ele].short)
        if (legend.length === 0) {
          legend.push('AC', 'WA')
        }
        this.largePie.legend.data = legend

        // 把ac的数据提取出来放在最后
        let acCount = problemData.statistic_info['0']
        delete problemData.statistic_info['0']

        let largePieData = []
        Object.keys(problemData.statistic_info).forEach(ele => {
          largePieData.push({name: JUDGE_STATUS[ele].short, value: problemData.statistic_info[ele]})
        })
        largePieData.push({name: 'AC', value: acCount})
        this.largePie.series[0].data = largePieData
      },
      handleRoute (route) {
        this.$router.push(route)
      },
      onChangeLang (newLang) {
        if (this.problem.template[newLang]) {
          if (this.code.trim() === '') {
            this.code = this.problem.template[newLang]
          }
        }
        this.language = newLang
      },
      onChangeTheme (newTheme) {
        this.theme = newTheme
      },
      onResetToTemplate () {
        this.$Modal.confirm({
          content: this.$i18n.t('m.Are_you_sure_you_want_to_reset_your_code'),
          onOk: () => {
            let template = this.problem.template
            if (template && template[this.language]) {
              this.code = template[this.language]
            } else {
              this.code = ''
            }
          }
        })
      },
      checkSubmissionStatus () {
        // 使用setTimeout避免一些问题
        if (this.refreshStatus) {
          // 如果之前的提交状态检查还没有停止,则停止,否则将会失去timeout的引用造成无限请求
          clearTimeout(this.refreshStatus)
        }
        const checkStatus = () => {
          if (!this.$store.getters.isAuthenticated) {
            clearTimeout(this.refreshStatus)
            return
          }
          let id = this.submissionId
          api.getSubmission(id).then(res => {
            this.result = res.data.data
            if (Object.keys(res.data.data.statistic_info).length !== 0) {
              this.submitting = false
              this.submitted = false
              clearTimeout(this.refreshStatus)
              this.showResultModal(res.data.data)
              this.init()
            } else {
              this.refreshStatus = setTimeout(checkStatus, 2000)
            }
          }, res => {
            this.submitting = false
            clearTimeout(this.refreshStatus)
          })
        }
        this.refreshStatus = setTimeout(checkStatus, 2000)
      },
      showResultModal (data) {
        this.resultDetail = data || {}
        this.resultModalVisible = true
        if (this.resultDetail.result === 0) {
          this.$nextTick(() => this.startFireworks())
        }
      },
      startFireworks () {
        this.stopFireworks()
        const canvas = this.$refs.fireworksCanvas
        if (!canvas) {
          return
        }
        const dpr = window.devicePixelRatio || 1
        const W = window.innerWidth
        const H = window.innerHeight
        canvas.width = W * dpr
        canvas.height = H * dpr
        canvas.style.width = W + 'px'
        canvas.style.height = H + 'px'
        const ctx = canvas.getContext('2d')
        ctx.scale(dpr, dpr)
        const colors = ['#ff5a5f', '#ffb400', '#2d8cf0', '#36d1a0', '#b37feb', '#ff85c0', '#ffd93d']
        const bursts = [
          [W * 0.5, H * 0.3], [W * 0.27, H * 0.42], [W * 0.73, H * 0.42],
          [W * 0.38, H * 0.6], [W * 0.62, H * 0.62], [W * 0.5, H * 0.48]
        ]
        let particles = []
        let lastBurst = 0
        let start = 0
        const explode = (x, y) => {
          const count = 70
          for (let i = 0; i < count; i++) {
            const angle = (Math.PI * 2 * i) / count + Math.random() * 0.2
            const speed = 1.8 + Math.random() * 3.6
            particles.push({
              x, y,
              vx: Math.cos(angle) * speed,
              vy: Math.sin(angle) * speed,
              life: 70 + Math.random() * 40,
              maxLife: 110,
              color: colors[(Math.random() * colors.length) | 0],
              size: 1.4 + Math.random() * 2.4
            })
          }
        }
        const draw = (now) => {
          if (!start) {
            start = now
          }
          ctx.clearRect(0, 0, W, H)
          if (bursts.length && now - start > 120 && now - lastBurst > 220) {
            const b = bursts.shift()
            explode(b[0], b[1])
            lastBurst = now
          }
          particles.forEach(p => {
            p.x += p.vx
            p.y += p.vy
            p.vx *= 0.985
            p.vy = p.vy * 0.985 + 0.05
            p.life -= 1
            if (p.life > 0) {
              ctx.globalAlpha = Math.max(p.life / p.maxLife, 0)
              ctx.fillStyle = p.color
              ctx.beginPath()
              ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2)
              ctx.fill()
            }
          })
          particles = particles.filter(p => p.life > 0)
          ctx.globalAlpha = 1
          if (now - start < 2600 || particles.length) {
            this.fireworksRaf = window.requestAnimationFrame(draw)
          } else {
            ctx.clearRect(0, 0, W, H)
            this.fireworksActive = false
          }
        }
        this.fireworksActive = true
        this.fireworksRaf = window.requestAnimationFrame(draw)
      },
      stopFireworks () {
        if (this.fireworksRaf) {
          window.cancelAnimationFrame(this.fireworksRaf)
          this.fireworksRaf = null
        }
        this.fireworksActive = false
      },
      goSubmissionDetail () {
        const id = this.submissionId || this.resultDetail.id
        if (!id) return
        this.resultModalVisible = false
        this.$router.push({name: 'submission-details', params: {id: id}})
      },
      submitCode () {
        if (this.code.trim() === '') {
          this.$error(this.$i18n.t('m.Code_can_not_be_empty'))
          return
        }
        this.submissionId = ''
        this.result = {result: 9}
        this.submitting = true
        let data = {
          problem_id: this.problem.id,
          language: this.language,
          code: this.code,
          contest_id: this.contestID,
          exercise_id: this.exerciseId
        }
        if (this.captchaRequired) {
          data.captcha = this.captchaCode
        }
        const submitFunc = (data, detailsVisible) => {
          this.statusVisible = true
          api.submitCode(data).then(res => {
            this.submissionId = res.data.data && res.data.data.submission_id
            // 定时检查状态
            this.submitting = false
            this.submissionExists = true
            if (!detailsVisible) {
              this.$Modal.success({
                title: this.$i18n.t('m.Success'),
                content: this.$i18n.t('m.Submit_code_successfully')
              })
              return
            }
            this.submitted = true
            this.checkSubmissionStatus()
          }, res => {
            this.getCaptchaSrc()
            if (res.data.data.startsWith('Captcha is required')) {
              this.captchaRequired = true
            }
            this.submitting = false
            this.statusVisible = false
          })
        }

        if (this.contestRuleType === 'OI' && !this.OIContestRealTimePermission) {
          if (this.submissionExists) {
            this.$Modal.confirm({
              title: '',
              content: '<h3>' + this.$i18n.t('m.You_have_submission_in_this_problem_sure_to_cover_it') + '<h3>',
              onOk: () => {
                // 暂时解决对话框与后面提示对话框冲突的问题(否则一闪而过）
                setTimeout(() => {
                  submitFunc(data, false)
                }, 1000)
              },
              onCancel: () => {
                this.submitting = false
              }
            })
          } else {
            submitFunc(data, false)
          }
        } else {
          submitFunc(data, true)
        }
      },
      onCopy (event) {
        this.$success('Code copied')
      },
      onCopyError (e) {
        this.$error('Failed to copy code')
      }
    },
    computed: {
      ...mapGetters(['problemSubmitDisabled', 'contestRuleType', 'OIContestRealTimePermission', 'contestStatus']),
      contest () {
        return this.$store.state.contest.contest
      },
      contestEnded () {
        return this.contestStatus === CONTEST_STATUS.ENDED
      },
      submissionStatus () {
        return {
          text: JUDGE_STATUS[this.result.result]['name'],
          color: JUDGE_STATUS[this.result.result]['color']
        }
      },
      submissionRoute () {
        if (this.contestID) {
          return {name: 'contest-submission-list', query: {problemID: this.problemID}}
        } else {
          return {name: 'submission-list', query: {problemID: this.problemID}}
        }
      },
      resultStatus () {
        return JUDGE_STATUS[this.resultDetail.result] || {}
      },
      resultShort () {
        return this.resultStatus.short || '--'
      },
      resultName () {
        const name = this.resultStatus.name
        return name ? this.$i18n.t('m.' + name.replace(/ /g, '_')) : '未知状态'
      },
      resultTone () {
        const type = this.resultStatus.type
        if (type === 'success') return 'success'
        if (type === 'error') return 'error'
        if (type === 'warning') return 'warn'
        return 'info'
      },
      resultSubtitle () {
        if (this.resultDetail.result === 0) return '答对了，继续保持'
        if (this.resultDetail.result === -2) return '编译未通过，请检查代码'
        if (this.resultDetail.result === -1) return '答案不对，再仔细检查一下思路'
        if (this.resultDetail.result === 1 || this.resultDetail.result === 2) return '程序运行超时，尝试优化算法'
        if (this.resultDetail.result === 3) return '内存使用超出限制'
        if (this.resultDetail.result === 4) return '程序运行异常，检查数组越界或除零'
        return '存在未通过的测试点，继续加油'
      },
      resultBadge () {
        return this.resultDetail.result === 0 ? 'PASS' : 'FAIL'
      },
      resultIcon () {
        const result = this.resultDetail.result
        if (result === 0) return 'ios-trophy'
        if (result === -2) return 'ios-bug'
        if (result === 1 || result === 2) return 'ios-time'
        if (result === 3) return 'ios-cube'
        if (result === 4) return 'ios-flash'
        if (result === 5) return 'ios-settings'
        return 'ios-close'
      },
      resultIconColor () {
        if (this.resultTone === 'success') return '#19be6b'
        if (this.resultTone === 'error') return '#ed4014'
        if (this.resultTone === 'warn') return '#ff9900'
        return '#2d8cf0'
      },
      userAvatar () {
        const profile = this.$store.getters.profile || {}
        return profile.avatar || '/public/avatar/default.png'
      },
      resultTitle () {
        if (this.resultDetail.result === 0) return '回答正确！'
        const name = this.resultStatus.name
        return name ? this.$i18n.t('m.' + name.replace(/ /g, '_')) : '判题结果'
      },
      resultInfo () {
        return this.resultDetail.statistic_info || {}
      },
      resultTime () {
        return utils.submissionTimeFormat(this.resultInfo.time_cost)
      },
      resultMemory () {
        return utils.submissionMemoryFormat(this.resultInfo.memory_cost)
      },
      resultScore () {
        const score = this.resultInfo.score
        return (score === undefined || score === null) ? null : score
      },
      resultCoin () {
        return this.resultDetail.coin_reward || 0
      },
      resultErr () {
        return this.resultInfo.err_info || ''
      }
    },
    beforeRouteLeave (to, from, next) {
      // 防止切换组件后仍然不断请求
      clearInterval(this.refreshStatus)

      this.$store.commit(types.CHANGE_CONTEST_ITEM_VISIBLE, {menu: true})
      storage.set(buildProblemCodeKey(this.problem._id, from.params.contestID), {
        code: this.code,
        language: this.language,
        theme: this.theme
      })
      next()
    },
    watch: {
      '$route' () {
        this.init()
      }
    }
  }
</script>

<style lang="less" scoped>
  .card-title {
    margin-left: 8px;
  }

  .flex-container {
    #problem-main {
      flex: auto;
      margin-right: 18px;
    }
    #right-column {
      flex: none;
      width: 220px;
    }
  }

  #problem-content {
    margin-top: -50px;
    .title {
      font-size: 20px;
      font-weight: 400;
      margin: 25px 0 8px 0;
      color: #3091f2;
      .copy {
        padding-left: 8px;
      }
    }
    p.content {
      margin-left: 25px;
      margin-right: 20px;
      font-size: 15px
    }
    .sample {
      align-items: stretch;
      &-input, &-output {
        width: 50%;
        flex: 1 1 auto;
        display: flex;
        flex-direction: column;
        margin-right: 5%;
      }
      pre {
        flex: 1 1 auto;
        align-self: stretch;
        border-style: solid;
        background: transparent;
      }
    }
  }

  #submit-code {
    margin-top: 20px;
    margin-bottom: 20px;
    .status {
      float: left;
      span {
        margin-right: 10px;
        margin-left: 10px;
      }
    }
    .captcha-container {
      display: inline-block;
      .captcha-code {
        width: auto;
        margin-top: -20px;
        margin-left: 20px;
      }
    }
  }

  #info {
    margin-bottom: 20px;
    margin-top: 20px;
    ul {
      list-style-type: none;
      li {
        border-bottom: 1px dotted #e9eaec;
        margin-bottom: 10px;
        p {
          display: inline-block;
        }
        p:first-child {
          width: 90px;
        }
        p:last-child {
          float: right;
        }
      }
    }
  }

  .fl-right {
    float: right;
  }

  #pieChart {
    .echarts {
      height: 250px;
      width: 210px;
    }
    #detail {
      position: absolute;
      right: 10px;
      top: 10px;
    }
  }

  #pieChart-detail {
    margin-top: 20px;
    width: 500px;
    height: 480px;
  }
</style>

<style lang="less">
  .judge-result-modal {
    .ivu-modal-body {
      padding: 0;
    }
  }

  .jr-card {
    padding: 26px 24px 18px;
    text-align: center;
    background: #fff;
    border-radius: 14px;
    animation: jr-pop .32s cubic-bezier(.2, 1.3, .4, 1);
  }

  .jr-pill {
    display: inline-block;
    padding: 1px 16px;
    border-radius: 7px;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 4px;
    margin-bottom: 14px;
  }
  .jr-pill-success { color: #19be6b; border: 2px solid #19be6b; background: #f0fff6; }
  .jr-pill-error { color: #ed4014; border: 2px solid #ed4014; background: #fff3f0; }
  .jr-pill-warn { color: #ff9900; border: 2px solid #ff9900; background: #fff9ef; }
  .jr-pill-info { color: #2d8cf0; border: 2px solid #2d8cf0; background: #f0f7ff; }

  .jr-emblem {
    width: 92px;
    height: 92px;
    margin: 0 auto 14px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    border: 2px solid #dbe7ff;
    box-shadow: 0 0 0 6px #f2f7ff, 0 10px 24px rgba(45, 140, 240, .12);
  }
  .jr-avatar {
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 50%;
    display: block;
  }
  .jr-emblem-success { color: #19be6b; border-color: #b7f0d1; box-shadow: 0 0 0 6px #f0fff6, 0 10px 24px rgba(25, 190, 107, .12); }
  .jr-emblem-error { color: #ed4014; border-color: #ffd2c7; box-shadow: 0 0 0 6px #fff3f0, 0 10px 24px rgba(237, 64, 20, .12); }
  .jr-emblem-warn { color: #ff9900; border-color: #ffe4b3; box-shadow: 0 0 0 6px #fff9ef, 0 10px 24px rgba(255, 153, 0, .12); }
  .jr-emblem-info { color: #2d8cf0; border-color: #c8e0ff; box-shadow: 0 0 0 6px #f0f7ff, 0 10px 24px rgba(45, 140, 240, .12); }

  .jr-big-title {
    margin: 0;
    font-size: 28px;
    font-weight: 700;
    color: #303133;
  }
  .jr-big-sub {
    margin: 6px 0 0;
    font-size: 14px;
    color: #909399;
  }

  .jr-coin-pill {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    margin-top: 16px;
    padding: 9px 24px;
    border-radius: 999px;
    background: #fffaf0;
    border: 2px solid #ffd666;
    box-shadow: 0 6px 16px rgba(255, 184, 0, .18);
  }
  .jr-coin-dot {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #fff1a8, #ffc107 60%, #f0a800);
    box-shadow: inset 0 0 0 2px #ffe680;
  }
  .jr-coin-text {
    font-size: 20px;
    font-weight: 700;
    color: #ff9900;
  }

  .jr-line {
    margin-top: 16px;
    font-size: 13px;
    color: #909399;
  }
  .jr-dot {
    margin: 0 8px;
    color: #dcdfe6;
  }

  .jr-err {
    margin-top: 14px;
    text-align: left;
  }
  .jr-err-title {
    display: block;
    font-size: 13px;
    color: #515a6e;
    margin-bottom: 6px;
  }
  .jr-err pre {
    margin: 0;
    padding: 10px 12px;
    background: #f7f8fa;
    border-radius: 8px;
    font-size: 12px;
    color: #606266;
    max-height: 160px;
    overflow: auto;
    white-space: pre-wrap;
    word-break: break-all;
  }

  .jr-next-btn {
    width: 100%;
    height: 46px;
    margin-top: 20px;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    box-shadow: 0 8px 20px rgba(45, 140, 240, .3);
  }
  .jr-detail-btn {
    width: 100%;
    margin-top: 6px;
    color: #80848f;
  }

  @keyframes jr-pop {
    from { transform: scale(.9); opacity: 0; }
    to { transform: scale(1); opacity: 1; }
  }

  .fireworks-canvas {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1200;
  }
</style>
