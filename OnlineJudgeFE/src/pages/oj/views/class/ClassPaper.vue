<template>
  <Row type="flex">
    <Col :span="24">
      <Panel id="paper-detail" shadow>
        <div slot="title">
          <span class="back" @click="goClass">{{ paper.class_name }}</span>
          <Icon type="ios-arrow-forward"></Icon>
          <span class="title-name">{{ paper.title }}</span>
          <Tag :color="statusInfo.color">{{ statusInfo.text }}</Tag>
          <Tag v-if="!paper.visible" color="default">草稿</Tag>
        </div>
        <div slot="extra" v-if="paper.can_manage">
          <Button type="primary" icon="plus" @click="openQuestion">添加题目</Button>
          <Button style="margin-left: 8px" icon="ios-cloud-upload-outline" @click="openImport">批量导入</Button>
          <Button style="margin-left: 8px" @click="openEdit">编辑</Button>
          <Button style="margin-left: 8px" @click="togglePublish">{{ paper.visible ? '撤回' : '发布' }}</Button>
          <Button type="error" style="margin-left: 8px" @click="removePaper">删除</Button>
        </div>

        <Alert v-if="contestId && paper.my_latest" type="warning" show-icon
               class="paper-submitted-alert">
          已提交（比赛模式），如需重新提交请联系老师解锁
        </Alert>
        <div class="paper-meta">
          <span>题数：{{ questions.length }}</span>
          <span>总分：{{ totalScore }}</span>
          <span>开始：{{ formatTime(paper.start_time) }}</span>
          <span>结束：{{ paper.end_time ? formatTime(paper.end_time) : '长期开放' }}</span>
          <span v-if="paper.duration && examRemaining !== null" class="exam-timer"
                :class="{ending: examRemaining <= 60}">
            剩余 {{ formatRemaining(examRemaining) }}
          </span>
          <span v-if="!isTeacher && paper.my_best !== null && paper.my_best !== undefined">
            历史最好：{{ paper.my_best }} / {{ totalScore }}
          </span>
          <span v-if="paper.exercise_title">来源题单：{{ paper.exercise_title }}</span>
          <a v-if="paper.contest_id" class="switch" @click="goClass">返回比赛</a>
          <a v-else-if="paper.class_id || paper.exercise_id" class="switch"
             @click="goClass">返回班级</a>
        </div>
        <p class="description" v-if="paper.description" v-html="md(paper.description)"></p>

        <!-- 教师：题目预览 + 成绩 -->
        <template v-if="isTeacher">
          <div v-for="(q, index) in questions" :key="q.id" class="question-card">
            <div class="question-head">
              <span class="q-index">{{ index + 1 }}</span>
              <Tag :color="typeInfo(q.question_type).color">{{ typeInfo(q.question_type).text }}</Tag>
              <span class="q-score">{{ q.score }} 分</span>
              <span class="q-actions">
                <Button size="small" @click="editQuestion(q)">编辑</Button>
                <Button size="small" type="error" style="margin-left: 6px"
                        @click="removeQuestion(q)">删除</Button>
              </span>
            </div>
            <div class="q-content" v-html="md(q.content)"></div>
            <ul v-if="q.options && q.options.length" class="q-options">
              <li v-for="opt in q.options" :key="opt.key">
                <span v-html="md(opt.key + '. ' + opt.text)"></span>
              </li>
            </ul>
            <div class="q-answer">答案：{{ answerTextByValue(q.answer) }}</div>
            <div class="q-analysis" v-if="q.analysis">
              解析：<span v-html="md(q.analysis)"></span>
            </div>
          </div>
          <p v-if="questions.length === 0" class="empty">
            还没有题目，点击右上角「添加题目」开始组卷。
          </p>

          <h3 class="section-title">学生成绩</h3>
          <Table :columns="scoreColumns" :data="scores" border></Table>
        </template>

        <!-- 学生：答题 / 结果 -->
        <template v-else>
          <template v-if="!showResult">
            <div v-for="(q, index) in questions" :key="q.id" class="question-card">
              <div class="question-head">
                <span class="q-index">{{ index + 1 }}</span>
                <Tag :color="typeInfo(q.question_type).color">{{ typeInfo(q.question_type).text }}</Tag>
                <span class="q-score">{{ q.score }} 分</span>
              </div>
              <div class="q-content" v-html="md(q.content)"></div>
              <div class="q-body">
                <RadioGroup v-if="q.question_type === 'single'" v-model="answers[q.id]">
                  <Radio v-for="opt in q.options" :key="opt.key" :label="opt.key">
                    <span v-html="md(opt.key + '. ' + opt.text)"></span>
                  </Radio>
                </RadioGroup>
                <CheckboxGroup v-else-if="q.question_type === 'multiple'" v-model="answers[q.id]">
                  <Checkbox v-for="opt in q.options" :key="opt.key" :label="opt.key">
                    <span v-html="md(opt.key + '. ' + opt.text)"></span>
                  </Checkbox>
                </CheckboxGroup>
                <RadioGroup v-else-if="q.question_type === 'judge'" v-model="answers[q.id]">
                  <Radio :label="true">正确</Radio>
                  <Radio :label="false">错误</Radio>
                </RadioGroup>
                <div v-else-if="q.question_type === 'fill'" class="fill-blanks">
                  <Input v-for="(blank, blankIndex) in blankCount(q)" :key="blankIndex"
                         v-model="answers[q.id][blankIndex]"
                         :placeholder="'第 ' + (blankIndex + 1) + ' 空'"
                         style="width: 220px; margin-right: 8px"/>
                </div>
              </div>
            </div>
            <p v-if="questions.length === 0" class="empty">试卷还没有题目。</p>
            <div class="submit-bar" v-if="questions.length">
              <Button type="primary" size="large" :loading="submitting" @click="submit">交卷</Button>
            </div>
          </template>

          <template v-else-if="showResult && canSeeScore">
            <Alert type="success" show-icon>
              本次得分：<b>{{ result.score }}</b> / {{ result.total_score }}
              <span v-if="paper.my_best !== null && paper.my_best !== undefined">
                （历史最好 {{ paper.my_best }} 分）
              </span>
            </Alert>
            <div v-for="(q, index) in questions" :key="q.id" class="question-card">
              <div class="question-head">
                <span class="q-index">{{ index + 1 }}</span>
                <Tag :color="typeInfo(q.question_type).color">{{ typeInfo(q.question_type).text }}</Tag>
                <Tag :color="resultItem(q.id).correct ? 'green' : 'red'">
                  {{ resultItem(q.id).correct ? '答对' : '答错' }}
                </Tag>
                <span class="q-score">{{ resultItem(q.id).score }} / {{ q.score }} 分</span>
              </div>
              <div class="q-content" v-html="md(q.content)"></div>
              <ul v-if="q.options && q.options.length" class="q-options">
                <li v-for="opt in q.options" :key="opt.key">
                  <span v-html="md(opt.key + '. ' + opt.text)"></span>
                </li>
              </ul>
              <div class="q-answer">你的答案：{{ givenText(q) }}</div>
              <div class="q-answer">正确答案：{{ answerTextByValue(resultItem(q.id).correct_answer) }}</div>
              <div class="q-analysis" v-if="resultItem(q.id).analysis">
                解析：<span v-html="md(resultItem(q.id).analysis)"></span>
              </div>
            </div>
            <div class="submit-bar">
              <Button v-if="canRetry" type="primary" @click="retry">再次作答</Button>
              <Alert v-else type="warning" style="display: inline-block">比赛模式只能提交一次，如需重新提交请联系老师解锁</Alert>
            </div>
          </template>

          <template v-else-if="showResult">
            <Alert type="success" show-icon>
              提交成功，等待老师评阅。
            </Alert>
          </template>
        </template>

        <template v-if="!isTeacher && myRecords.length">
          <h3 class="section-title">我的提交记录</h3>
          <Table :columns="recordColumns" :data="myRecords" border></Table>
        </template>

        <template v-if="!isTeacher && canViewScores">
          <h3 class="section-title">学生成绩</h3>
          <Table :columns="scoreColumns" :data="scores" border></Table>
        </template>
      </Panel>

      <Modal v-model="resultVisible" class-name="paper-result-modal" :footer-hide="true" width="420">
        <div class="pr-card">
          <div class="pr-badge" :class="canSeeScore && result && result.score >= result.total_score ? 'ok' : 'warn'">
            {{ canSeeScore ? (result && result.score >= result.total_score ? 'PASS' : 'SCORE') : 'OK' }}
          </div>
          <h2 class="pr-score" v-if="canSeeScore">{{ result ? result.score : 0 }} <span>/ {{ result ? result.total_score : 0 }}</span></h2>
          <h2 class="pr-score" v-else>提交成功</h2>
          <p class="pr-sub">
            <template v-if="canSeeScore">本次得分
              <span v-if="paper.my_best !== null && paper.my_best !== undefined">
                （历史最好 {{ paper.my_best }} 分）
              </span>
            </template>
            <template v-else>等待老师评阅</template>
          </p>
          <div class="pr-actions">
            <Button type="primary" long @click="resultVisible = false">关闭</Button>
            <Button v-if="canRetry" long style="margin-top: 8px"
                    @click="retry(); resultVisible = false">再次作答</Button>
          </div>
        </div>
      </Modal>

      <Modal v-model="questionVisible" :title="questionForm.id ? '编辑题目' : '添加题目'"
             :mask-closable="false" width="700">
        <Form :label-width="90">
          <FormItem label="题型">
            <RadioGroup v-model="questionForm.question_type" @on-change="onTypeChange">
              <Radio label="single">单选题</Radio>
              <Radio label="multiple">多选题</Radio>
              <Radio label="judge">判断题</Radio>
              <Radio label="fill">填空题</Radio>
            </RadioGroup>
          </FormItem>
          <FormItem label="题干">
            <Input v-model="questionForm.content" type="textarea" :rows="3"
                   placeholder="填空题请用 __ 表示每个空，例如：1+1=__，2+2=__"/>
          </FormItem>
          <FormItem v-if="questionForm.question_type === 'single' || questionForm.question_type === 'multiple'"
                    label="选项">
            <Input v-model="questionForm.optionsText" type="textarea" :rows="4"
                   placeholder="每行一个选项，自动编号 A/B/C/D..."/>
          </FormItem>
          <FormItem v-if="questionForm.question_type === 'single' || questionForm.question_type === 'multiple'"
                    label="正确答案">
            <Input v-model="questionForm.answerText"
                   :placeholder="questionForm.question_type === 'single' ? '如：A' : '如：A,C'"/>
          </FormItem>
          <FormItem v-if="questionForm.question_type === 'judge'" label="正确答案">
            <RadioGroup v-model="questionForm.judgeAnswer">
              <Radio :label="true">正确</Radio>
              <Radio :label="false">错误</Radio>
            </RadioGroup>
          </FormItem>
          <FormItem v-if="questionForm.question_type === 'fill'" label="填空答案">
            <Input v-model="questionForm.answerText" type="textarea" :rows="3"
                   placeholder="每行一个空的答案；同一个空有多个可接受答案时用 | 分隔，如：北京|Beijing"/>
          </FormItem>
          <FormItem label="分值">
            <InputNumber v-model="questionForm.score" :min="1" :max="100"/>
          </FormItem>
          <FormItem label="解析">
            <Input v-model="questionForm.analysis" type="textarea" :rows="2" placeholder="可留空"/>
          </FormItem>
        </Form>
        <div slot="footer">
          <Button @click="questionVisible = false">取消</Button>
          <Button type="primary" :loading="savingQuestion" @click="saveQuestion">保存</Button>
        </div>
      </Modal>

      <Modal v-model="importVisible" title="批量导入题目" :mask-closable="false" width="780">
        <Alert type="info">
          按下面的格式粘贴多道题即可一次导入；选择题选项每行一个（A. B. C. …），
          填空题题干用 <b>__</b> 表示空，多个空之间用「;」分隔，同一个空的多个可接受答案用「|」分隔。
          也支持直接粘贴 JSON 数组。
          <b>题干、选项、解析支持 Markdown 语法</b>（**粗体**、`代码`、列表、代码块、链接等），显示时自动渲染。
        </Alert>
        <pre class="import-sample" v-text="importSample"></pre>
        <Input v-model="importText" type="textarea" :rows="12"
               placeholder="粘贴题目文本（或 JSON 数组）"/>
        <p v-if="importResult" class="import-result">{{ importResult }}</p>
        <div slot="footer">
          <Button @click="importText = importSample">填充示例</Button>
          <Button @click="importVisible = false">关闭</Button>
          <Button type="primary" :loading="importing" @click="doImport">导入</Button>
        </div>
      </Modal>

      <Modal v-model="editVisible" title="编辑试卷" :mask-closable="false" width="620">
        <Form :label-width="90">
          <FormItem label="试卷名称"><Input v-model="editForm.title"/></FormItem>
          <FormItem label="说明"><Input v-model="editForm.description" type="textarea" :rows="3"/></FormItem>
          <FormItem label="开始时间">
            <DatePicker v-model="editForm.start_time" type="datetime" format="yyyy-MM-dd HH:mm"></DatePicker>
          </FormItem>
          <FormItem label="结束时间">
            <DatePicker v-model="editForm.end_time" type="datetime" format="yyyy-MM-dd HH:mm"></DatePicker>
          </FormItem>
          <FormItem label="限时（分钟）">
            <InputNumber v-model="editForm.duration" :min="0" :max="1440"/>
            <span class="form-hint">0 表示不限时；到时间自动交卷</span>
          </FormItem>
        </Form>
        <div slot="footer">
          <Button @click="editVisible = false">取消</Button>
          <Button type="primary" :loading="saving" @click="saveEdit">保存</Button>
        </div>
      </Modal>
    </Col>
  </Row>
</template>

<script>
  import api from '@oj/api'
  import {renderMarkdown} from '@/utils/markdown'

  const STATUS = {
    not_start: {text: '未开始', color: 'default'},
    underway: {text: '进行中', color: 'green'},
    ended: {text: '已结束', color: 'red'}
  }

  const TYPES = {
    single: {text: '单选题', color: 'blue'},
    multiple: {text: '多选题', color: 'purple'},
    judge: {text: '判断题', color: 'cyan'},
    fill: {text: '填空题', color: 'orange'}
  }

  export default {
    name: 'class-paper',
    data () {
      return {
        exerciseId: undefined,
        contestId: undefined,
        examId: undefined,
        paper: {},
        questions: [],
        answers: {},
        result: null,
        resultVisible: false,
        canSeeScore: true,
        myRecords: [],
        recordColumns: [
          {title: '提交时间', width: 200, render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '得分', render: (h, params) => h('span', params.row.score + ' / ' + this.totalScore)}
        ],
        examRemaining: null,
        examTimer: null,
        showResult: false,
        submitting: false,
        scores: [],
        questionVisible: false,
        savingQuestion: false,
        questionForm: {},
        editVisible: false,
        saving: false,
        editForm: {},
        scoreColumns: [
          {title: '用户名', render: (h, params) => h('span', [
            params.row.username,
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '姓名', key: 'real_name'},
          {title: '角色', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.role === 'teacher' ? 'blue' : 'green'}
          }, params.row.role === 'teacher' ? '教师' : '学生')},
          {title: '最好成绩', width: 110, render: (h, params) => h('span',
            params.row.best_score === null || params.row.best_score === undefined
              ? '未作答' : params.row.best_score + ' / ' + this.totalScore)},
          {title: '提交次数', key: 'submissions', width: 100},
          {title: '最近提交', width: 180, render: (h, params) => h('span',
            params.row.last_time ? this.formatTime(params.row.last_time) : '—')}
        ],
        importVisible: false,
        importText: '',
        importing: false,
        importResult: '',
        importSample: '[单选] 中国的首都是？\n' +
          'A. 北京\nB. 上海\nC. 广州\nD. 深圳\n' +
          '答案：A\n分值：5\n解析：首都是北京。\n\n' +
          '[多选] 以下哪些是编程语言？\n' +
          'A. Python\nB. HTML\nC. Java\nD. CSS\n' +
          '答案：A,C\n分值：10\n\n' +
          '[判断] 地球是圆的。\n答案：正确\n分值：5\n\n' +
          '[填空] 1+1=__，首都是__。\n答案：2; 北京|Beijing\n分值：10'
      }
    },
    computed: {
      canRetry () {
        return !this.contestId || this.isTeacher
      },
      isTeacher () {
        return !!this.paper.can_manage
      },
      canViewScores () {
        return !!this.paper.can_view_scores
      },
      totalScore () {
        return this.questions.reduce((sum, item) => sum + (item.score || 0), 0)
      },
      statusInfo () {
        return STATUS[this.paper.status] || STATUS.underway
      }
    },
    mounted () {
      this.load()
    },
    watch: {
      '$route' () {
        this.load()
      },
      answers: {
        deep: true,
        handler () {
          this.saveAnswerCache()
        }
      }
    },
    beforeDestroy () {
      this.stopExamTimer()
    },
    methods: {
      md (text) {
        return renderMarkdown(text)
      },
      load () {
        this.exerciseId = this.$route.query.exercise_id || undefined
        this.contestId = this.$route.query.contest_id || undefined
        this.examId = this.$route.query.exam_id || undefined
        api.getClassPaper(this.$route.params.paperId, this.exerciseId, this.contestId, this.examId).then(res => {
          this.paper = res.data.data
          this.canSeeScore = this.paper.can_see_score !== false
          this.questions = this.paper.questions || []
          this.myRecords = this.paper.my_records || []
          this.resetAnswers()
          if (this.paper.my_latest && this.paper.my_latest.detail &&
              !localStorage.getItem(this.retryCacheKey())) {
            this.result = {
              score: this.paper.my_latest.score,
              total_score: this.totalScore,
              detail: this.paper.my_latest.detail || []
            }
            const given = this.paper.my_latest.answers || {}
            this.questions.forEach(q => {
              const value = given[q.id] !== undefined ? given[q.id] : given[String(q.id)]
              if (value === undefined || value === null) return
              if (q.question_type === 'fill') {
                const values = Array.isArray(value) ? value : [value]
                const blanks = new Array(this.blankCount(q)).fill('')
                values.forEach((item, index) => {
                  if (index < blanks.length) blanks[index] = item
                })
                this.answers[q.id] = blanks
              } else {
                this.answers[q.id] = value
              }
            })
            this.showResult = true
          }
          if (this.paper.can_manage || this.paper.can_view_scores) {
            this.loadScores()
          }
          this.startExamTimer()
        }, () => {
          this.$router.push({name: 'class-list'})
        })
      },
      resetAnswers () {
        const next = {}
        this.questions.forEach(q => {
          if (q.question_type === 'multiple') {
            next[q.id] = []
          } else if (q.question_type === 'fill') {
            next[q.id] = new Array(this.blankCount(q)).fill('')
          } else if (q.question_type === 'judge') {
            next[q.id] = null
          } else {
            next[q.id] = ''
          }
        })
        this.answers = next
        this.restoreAnswerCache()
      },
      answerCacheKey () {
        const username = (this.$store.getters.user || {}).username || 'anonymous'
        return 'paper_answers_' + (this.paper.id || '') + '_' + username
      },
      examStartKey () {
        const username = (this.$store.getters.user || {}).username || 'anonymous'
        return 'paper_start_' + (this.paper.id || '') + '_' + username
      },
      restoreAnswerCache () {
        if (this.isTeacher || this.paper.my_latest) return
        try {
          const cached = JSON.parse(localStorage.getItem(this.answerCacheKey()) || 'null')
          if (!cached || typeof cached !== 'object') return
          Object.keys(cached).forEach(key => {
            if (this.answers[key] !== undefined) this.answers[key] = cached[key]
          })
        } catch (e) {}
      },
      saveAnswerCache () {
        if (this.isTeacher || this.paper.my_latest) return
        try {
          localStorage.setItem(this.answerCacheKey(), JSON.stringify(this.answers))
        } catch (e) {}
      },
      startExamTimer () {
        this.stopExamTimer()
        const duration = this.paper.duration || 0
        if (this.isTeacher || !duration || this.paper.my_latest) return
        const key = this.examStartKey()
        let start = parseInt(localStorage.getItem(key) || '0', 10)
        if (!start || start > Date.now()) {
          start = Date.now()
          localStorage.setItem(key, String(start))
        }
        const deadline = start + duration * 60 * 1000
        const tick = () => {
          const remaining = Math.max(0, Math.floor((deadline - Date.now()) / 1000))
          this.examRemaining = remaining
          if (remaining <= 0) {
            this.stopExamTimer()
            this.autoSubmitExam()
          }
        }
        tick()
        this.examTimer = setInterval(tick, 1000)
      },
      stopExamTimer () {
        if (this.examTimer) {
          clearInterval(this.examTimer)
          this.examTimer = null
        }
      },
      autoSubmitExam () {
        if (this.isTeacher || this.showResult || this.submitting) return
        this.$info('答题时间到，正在自动交卷')
        this.submit()
      },
      formatRemaining (seconds) {
        const m = Math.floor(seconds / 60)
        const s = seconds % 60
        return (m < 10 ? '0' + m : m) + ':' + (s < 10 ? '0' + s : s)
      },
      blankCount (q) {
        const count = (q.content.match(/__/g) || []).length
        return count || 1
      },
      typeInfo (type) {
        return TYPES[type] || TYPES.single
      },
      formatTime (value) {
        return value ? new Date(value).toLocaleString() : ''
      },
      goClass () {
        if (this.paper.contest_id) {
          this.$router.push({name: 'contest-details',
            params: {contestID: this.paper.contest_id}})
        } else if (this.paper.exercise_id) {
          this.$router.push({name: 'class-exercise', params: {exerciseId: this.paper.exercise_id}})
        } else {
          this.$router.push({name: 'class-details', params: {classId: this.paper.class_id}})
        }
      },
      resultItem (questionId) {
        if (!this.result) return {correct: false, score: 0, correct_answer: '', analysis: ''}
        return (this.result.detail || []).find(item => item.question_id === questionId) ||
          {correct: false, score: 0, correct_answer: '', analysis: ''}
      },
      answerTextByValue (value) {
        if (value === true) return '正确'
        if (value === false) return '错误'
        if (Array.isArray(value)) return value.join('、')
        if (value === null || value === undefined) return '—'
        return String(value)
      },
      givenText (q) {
        const given = this.answers[q.id]
        if (q.question_type === 'judge') {
          if (given === true) return '正确'
          if (given === false) return '错误'
          return '未作答'
        }
        if (q.question_type === 'multiple') {
          return given && given.length ? given.join('、') : '未作答'
        }
        if (q.question_type === 'fill') {
          return given && given.some(item => (item || '').trim()) ? given.join(' / ') : '未作答'
        }
        return given ? given : '未作答'
      },
      submit () {
        if (!this.paper.visible) {
          this.$error('试卷尚未发布')
          return
        }
        const payload = {}
        this.questions.forEach(q => {
          let value = this.answers[q.id]
          if (q.question_type === 'multiple') {
            value = value || []
          } else if (q.question_type === 'fill') {
            value = (value || []).map(item => (item || '').trim())
          }
          payload[q.id] = value
        })
        const empty = Object.keys(payload).every(key => {
          const value = payload[key]
          if (value === null || value === undefined) return true
          if (Array.isArray(value)) return value.every(item => !String(item || '').trim())
          return !String(value).trim()
        })
        if (empty) {
          this.$Modal.confirm({
            title: '确认交卷',
            content: '你还没有作答任何题目，确定要交卷吗？',
            onOk: () => this.doSubmit(payload)
          })
          return
        }
        this.doSubmit(payload)
      },
      doSubmit (payload) {
        this.submitting = true
        api.submitPaper({paper_id: this.paper.id, exercise_id: this.exerciseId, contest_id: this.contestId, exam_id: this.examId, answers: payload}).then(res => {
          this.submitting = false
          this.result = res.data.data
          this.showResult = true
          this.resultVisible = true
          this.$info('得分 ' + this.result.score + ' / ' + this.result.total_score)
          this.stopExamTimer()
          this.clearPaperCaches()
          api.getClassPaper(this.paper.id, this.exerciseId, this.contestId, this.examId).then(detail => {
            this.paper = detail.data.data
          }, () => {})
        }, () => {
          this.submitting = false
        })
      },
      retry () {
        this.showResult = false
        this.result = null
        this.resultVisible = false
        this.clearPaperCaches()
        localStorage.setItem(this.retryCacheKey(), '1')
        this.resetAnswers()
        this.startExamTimer()
      },
      retryCacheKey () {
        const username = (this.$store.getters.user || {}).username || 'anonymous'
        return 'paper_retry_' + (this.paper.id || '') + '_' + username
      },
      clearPaperCaches () {
        Object.keys(localStorage).forEach(key => {
          if (key.indexOf('paper_answers_') === 0 ||
              key.indexOf('paper_start_') === 0 ||
              key.indexOf('paper_retry_') === 0) {
            localStorage.removeItem(key)
          }
        })
      },
      loadScores () {
        api.getPaperSubmissions(this.paper.id, this.exerciseId).then(res => {
          this.scores = res.data.data.members
        }, () => {})
      },
      openImport () {
        this.importText = ''
        this.importResult = ''
        this.importVisible = true
      },
      parseImport (raw) {
        const text = (raw || '').trim()
        if (!text) return []
        if (text.charAt(0) === '[' || text.charAt(0) === '{') {
          try {
            let data = JSON.parse(text)
            if (!Array.isArray(data)) data = data.questions || []
            return data.map(item => this.normalizeImport(item))
          } catch (e) {
            // 以 [ 开头但不是 JSON（例如 [单选] 模板），按文本格式解析
          }
        }
        return this.parseTextImport(text)
      },
      parseTextImport (text) {
        const typeMap = {'单选': 'single', '多选': 'multiple', '判断': 'judge', '填空': 'fill'}
        const questions = []
        let current = null
        const flush = () => {
          if (current && current.content.trim()) {
            current.answer = current.answerText
            questions.push(current)
          }
          current = null
        }
        text.split(/\r?\n/).forEach(rawLine => {
          const line = rawLine.replace(/\s+$/, '')
          const stripped = line.trim()
          if (!stripped) return
          const head = stripped.match(/^\[(单选|多选|判断|填空)题?\]\s*(.*)$/)
          if (head) {
            flush()
            current = {
              question_type: typeMap[head[1]],
              content: head[2].trim(),
              options: [],
              answerText: '',
              score: 5,
              analysis: ''
            }
            return
          }
          if (!current) return
          const option = stripped.match(/^([A-H])\s*[.、．:：]\s*(.+)$/)
          if (option && (current.question_type === 'single' || current.question_type === 'multiple')) {
            current.options.push({key: option[1], text: option[2].trim()})
            return
          }
          const answer = stripped.match(/^答案\s*[：:]\s*(.*)$/)
          if (answer) {
            current.answerText = answer[1].trim()
            return
          }
          const score = stripped.match(/^分值\s*[：:]\s*(\d+)/)
          if (score) {
            current.score = parseInt(score[1], 10)
            return
          }
          const analysis = stripped.match(/^解析\s*[：:]\s*(.*)$/)
          if (analysis) {
            current.analysis = analysis[1].trim()
            return
          }
          current.content += (current.content ? '\n' : '') + line
        })
        flush()
        return questions.map(item => this.normalizeImport(item))
      },
      normalizeImport (item) {
        const type = item.question_type || item.type
        const options = (item.options || []).map((opt, index) => {
          if (typeof opt === 'string') return {key: String.fromCharCode(65 + index), text: opt}
          return opt
        })
        let answer = item.answer
        if (answer === undefined || answer === null) answer = item.answerText
        if (type === 'single') {
          const match = String(answer || '').toUpperCase().match(/[A-H]/)
          answer = match ? match[0] : ''
        } else if (type === 'multiple') {
          const matched = Array.isArray(answer) ? answer : (String(answer || '').toUpperCase().match(/[A-H]/g) || [])
          answer = matched.map(value => String(value).trim().toUpperCase()).filter(value => value)
        } else if (type === 'judge') {
          if (typeof answer === 'string') {
            answer = /^(正确|对|是|true|t|yes|√|1)/i.test(answer.trim())
          } else {
            answer = !!answer
          }
        } else if (type === 'fill') {
          answer = Array.isArray(answer) ? answer : String(answer || '').split(/[;；]/)
          answer = answer.map(value => String(value).trim())
        }
        return {
          question_type: type,
          content: item.content || '',
          options,
          answer,
          score: parseInt(item.score, 10) || 5,
          analysis: item.analysis || ''
        }
      },
      doImport () {
        let questions = []
        try {
          questions = this.parseImport(this.importText)
        } catch (e) {
          this.$error('解析失败：' + e.message)
          return
        }
        if (!questions.length) {
          this.$error('没有解析到题目，请检查格式')
          return
        }
        this.importing = true
        this.importResult = ''
        let success = 0
        let failed = 0
        const next = (index) => {
          if (index >= questions.length) {
            this.importing = false
            this.importResult = '导入完成：成功 ' + success + ' 道，失败 ' + failed + ' 道'
            this.$info(this.importResult)
            this.importVisible = false
            this.load()
            return
          }
          const data = Object.assign({paper_id: this.paper.id}, questions[index])
          api.addPaperQuestion(data).then(() => {
            success++
          }, () => {
            failed++
          }).then(() => next(index + 1))
        }
        next(0)
      },
      openQuestion () {
        this.questionForm = {
          paper_id: this.paper.id,
          question_type: 'single',
          content: '',
          optionsText: '',
          answerText: '',
          judgeAnswer: true,
          score: 5,
          analysis: ''
        }
        this.questionVisible = true
      },
      editQuestion (q) {
        let optionsText = ''
        if (q.options && q.options.length) {
          optionsText = q.options.map(opt => opt.text).join('\n')
        }
        let answerText = ''
        if (q.question_type === 'multiple') {
          answerText = (q.answer || []).join(',')
        } else if (q.question_type === 'fill') {
          answerText = (q.answer || []).join('\n')
        } else if (q.question_type === 'single') {
          answerText = q.answer || ''
        }
        this.questionForm = {
          id: q.id,
          paper_id: this.paper.id,
          question_type: q.question_type,
          content: q.content,
          optionsText: optionsText,
          answerText: answerText,
          judgeAnswer: q.answer === true,
          score: q.score,
          analysis: q.analysis || ''
        }
        this.questionVisible = true
      },
      onTypeChange () {
        this.questionForm.answerText = ''
        this.questionForm.judgeAnswer = true
      },
      buildAnswer () {
        const form = this.questionForm
        if (form.question_type === 'single') {
          return (form.answerText || '').trim().toUpperCase()
        }
        if (form.question_type === 'multiple') {
          return (form.answerText || '').split(/[,，\s]+/).map(item => item.trim().toUpperCase())
            .filter(item => item)
        }
        if (form.question_type === 'judge') {
          return form.judgeAnswer
        }
        return (form.answerText || '').split('\n').map(item => item.trim()).filter(item => item)
      },
      saveQuestion () {
        const form = this.questionForm
        if (!form.content || !form.content.trim()) {
          this.$error('请填写题干')
          return
        }
        let options = []
        if (form.question_type === 'single' || form.question_type === 'multiple') {
          options = (form.optionsText || '').split('\n').map(item => item.trim())
            .filter(item => item)
            .map((text, index) => ({key: String.fromCharCode(65 + index), text}))
          if (options.length < 2) {
            this.$error('至少填写两个选项')
            return
          }
        }
        const answer = this.buildAnswer()
        if (form.question_type !== 'judge' && (!answer || answer.length === 0)) {
          this.$error('请填写正确答案')
          return
        }
        const payload = {
          paper_id: this.paper.id,
          question_type: form.question_type,
          content: form.content.trim(),
          options,
          answer,
          score: form.score,
          analysis: form.analysis || ''
        }
        this.savingQuestion = true
        const request = form.id
          ? api.updatePaperQuestion(Object.assign({id: form.id}, payload))
          : api.addPaperQuestion(payload)
        request.then(() => {
          this.savingQuestion = false
          this.questionVisible = false
          this.load()
        }, () => {
          this.savingQuestion = false
        })
      },
      removeQuestion (q) {
        this.$Modal.confirm({
          title: '删除题目',
          content: '确定删除这道题？',
          onOk: () => {
            api.deletePaperQuestion(q.id).then(() => this.load(), () => {})
          }
        })
      },
      togglePublish () {
        api.updateClassPaper({
          id: this.paper.id,
          title: this.paper.title,
          description: this.paper.description,
          start_time: this.paper.start_time,
          end_time: this.paper.end_time,
          visible: !this.paper.visible
        }).then(() => {
          this.$info(this.paper.visible ? '已撤回' : '已发布')
          this.load()
        }, () => {})
      },
      openEdit () {
        this.editForm = {
          id: this.paper.id,
          title: this.paper.title,
          description: this.paper.description,
          start_time: this.paper.start_time ? new Date(this.paper.start_time) : new Date(),
          end_time: this.paper.end_time ? new Date(this.paper.end_time) : null,
          duration: this.paper.duration || 0
        }
        this.editVisible = true
      },
      saveEdit () {
        const data = Object.assign({}, this.editForm, {
          exercise_id: this.exerciseId,
          start_time: this.editForm.start_time ? new Date(this.editForm.start_time).toISOString() : null,
          end_time: this.editForm.end_time ? new Date(this.editForm.end_time).toISOString() : null,
          duration: this.editForm.duration || 0,
          visible: this.paper.visible
        })
        this.saving = true
        api.updateClassPaper(data).then(() => {
          this.saving = false
          this.editVisible = false
          this.load()
        }, () => {
          this.saving = false
        })
      },
      removePaper () {
        this.$Modal.confirm({
          title: '删除试卷',
          content: '确定删除该试卷？学生成绩也会删除。',
          onOk: () => {
            api.deleteClassPaper(this.paper.id).then(() => this.goClass(), () => {})
          }
        })
      }
    }
  }
</script>

<style lang="less" scoped>
  #paper-detail {
    .back {
      cursor: pointer;
      color: #2d8cf0;
      margin-right: 6px;
    }
    .title-name {
      font-size: 18px;
      margin-right: 8px;
    }
    .paper-meta {
      color: #666;
      margin-bottom: 8px;
      span {
        margin-right: 20px;
      }
      .switch {
        color: #2d8cf0;
      }
      .exam-timer {
        color: #ff9900;
        font-weight: 600;
        &.ending {
          color: #ed4014;
        }
      }
    }
    .form-hint {
      margin-left: 8px;
      color: #909399;
      font-size: 12px;
    }
    .pr-card {
      text-align: center;
      padding: 10px 4px;
    }
    .pr-badge {
      display: inline-block;
      padding: 2px 16px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 4px;
      margin-bottom: 10px;
      &.ok {
        color: #19be6b;
        border: 2px solid #19be6b;
        background: #f0fff6;
      }
      &.warn {
        color: #ff9900;
        border: 2px solid #ff9900;
        background: #fff9ef;
      }
    }
    .pr-score {
      margin: 0;
      font-size: 40px;
      font-weight: 700;
      color: #2d8cf0;
      span {
        font-size: 20px;
        color: #909399;
        font-weight: 400;
      }
    }
    .pr-sub {
      margin: 4px 0 18px;
      color: #909399;
      font-size: 14px;
    }
    .pr-actions {
      padding: 0 8px;
    }
    .description {
      color: #666;
      margin-bottom: 12px;
      white-space: pre-wrap;
    }
    .empty {
      text-align: center;
      color: #80848f;
      padding: 30px 0;
    }
    .question-card {
      border: 1px solid #e8eaec;
      border-radius: 4px;
      padding: 14px 18px;
      margin-bottom: 14px;
      img {
        max-width: 100%;
        height: auto;
        vertical-align: middle;
      }
      /deep/ .q-options img,
      /deep/ .q-body img {
        max-height: 120px;
        width: auto;
      }
      .question-head {
        display: flex;
        align-items: center;
        margin-bottom: 8px;
        .q-index {
          display: inline-block;
          width: 24px;
          height: 24px;
          line-height: 24px;
          text-align: center;
          border-radius: 50%;
          background: #2d8cf0;
          color: #fff;
          margin-right: 8px;
          font-size: 13px;
        }
        .q-score {
          color: #ff9900;
          margin-left: 10px;
        }
        .q-actions {
          margin-left: auto;
        }
      }
      .q-content {
        font-size: 15px;
        margin-bottom: 10px;
        /deep/ .md-code {
          display: block;
          background: #f8f8f9;
          border: 1px solid #e8eaec;
          padding: 10px;
          margin: 8px 0;
          white-space: pre-wrap;
          font-family: Consolas, Monaco, monospace;
          font-size: 13px;
        }
        /deep/ code {
          background: #f4f4f5;
          padding: 1px 4px;
          border-radius: 3px;
        }
        /deep/ h1, /deep/ h2, /deep/ h3, /deep/ h4 {
          margin: 10px 0 4px;
        }
        /deep/ ul, /deep/ ol {
          padding-left: 22px;
          margin: 4px 0;
        }
      }
      .q-options,
      .q-analysis,
      .q-body {
        /deep/ p {
          display: inline;
          margin: 0;
        }
      }
      .q-options {
        margin-bottom: 10px;
        li {
          line-height: 26px;
          list-style: none;
        }
      }
      .q-body {
        .ivu-radio-wrapper,
        .ivu-checkbox-wrapper {
          display: block;
          margin-bottom: 6px;
        }
      }
      .q-answer {
        color: #19be6b;
        margin-top: 6px;
      }
      .q-analysis {
        color: #80848f;
        margin-top: 6px;
      }
    }
    .section-title {
      margin: 24px 0 10px;
    }
    .submit-bar {
      text-align: center;
      padding: 20px 0;
    }
    .import-sample {
      background: #f8f8f9;
      border: 1px solid #e8eaec;
      border-radius: 4px;
      padding: 10px 12px;
      font-size: 12px;
      line-height: 1.6;
      max-height: 220px;
      overflow: auto;
      margin-bottom: 10px;
      white-space: pre-wrap;
    }
    .import-result {
      color: #2d8cf0;
      margin-top: 10px;
    }
  }
</style>
