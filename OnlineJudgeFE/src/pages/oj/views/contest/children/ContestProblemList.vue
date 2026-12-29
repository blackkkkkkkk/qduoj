<template>
  <div>
    <Panel>
      <div slot="title">{{$t('m.Problems_List')}}</div>
      <Table v-if="contestRuleType == 'ACM' || OIContestRealTimePermission"
             :columns="ACMTableColumns"
             :data="problems"
             @on-row-click="goContestProblem"
             :no-data-text="$t('m.No_Problems')"></Table>
      <Table v-else
             :data="problems"
             :columns="OITableColumns"
             @on-row-click="goContestProblem"
             no-data-text="$t('m.No_Problems')"></Table>
      <div v-if="contestPapers.length" class="contest-papers">
        <h3 class="papers-title">试卷</h3>
        <Table :columns="paperColumns" :data="contestPapers" @on-row-click="goPaper"></Table>
      </div>
    </Panel>

    <Modal v-model="unlockVisible" :title="'解锁学生提交：' + (submissionPaper.title || '')"
           width="620" :footer-hide="true">
      <Table :columns="unlockColumns" :data="unlockStudents"
             :loading="submissionsLoading"></Table>
    </Modal>

    <Modal v-model="submissionVisible" :title="'提交记录：' + (submissionPaper.title || '')"
           width="760" :footer-hide="true">
      <div style="margin-bottom: 10px; text-align: right">
        <Button size="small" type="primary" @click="exportScores">导出成绩（CSV）</Button>
      </div>
      <Table :columns="submissionColumns" :data="submissions"
             :loading="submissionsLoading"></Table>
    </Modal>
  </div>
</template>

<script>
  import {mapState, mapGetters} from 'vuex'
  import api from '@oj/api'
  import {ProblemMixin} from '@oj/components/mixins'

  export default {
    name: 'ContestProblemList',
    mixins: [ProblemMixin],
    data () {
      return {
        submissionVisible: false,
        unlockVisible: false,
        unlockStudents: [],
        unlockColumns: [
          {title: '学生', render: (h, params) => h('span', [
            params.row.username,
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '提交次数', width: 100, key: 'count'},
          {title: '状态', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.unlocked ? 'green' : 'orange'}
          }, params.row.unlocked ? '已解锁' : '已锁定')},
          {title: '操作', width: 100, render: (h, params) => h('Button', {
            props: {size: 'small', type: 'primary'},
            on: {click: () => this.unlockStudent(params.row)}
          }, '解锁')}
        ],
        submissionsLoading: false,
        submissions: [],
        submissionPaper: {},
        submissionColumns: [
          {title: '学生', render: (h, params) => h('span', [
            params.row.username,
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '得分', width: 90, key: 'score'},
          {title: '提交次数', width: 90, key: 'count'},
          {title: '提交时间', width: 170, render: (h, params) => h('span', new Date(params.row.create_time).toLocaleString())},
          {title: '状态', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.unlocked ? 'green' : 'orange'}
          }, params.row.unlocked ? '已解锁' : '已锁定')}
        ],
        ACMTableColumns: [
          {
            title: '#',
            key: '_id',
            sortType: 'asc',
            width: 150
          },
          {
            title: this.$i18n.t('m.Title'),
            key: 'title'
          },
          {
            title: this.$i18n.t('m.Total'),
            key: 'submission_number'
          },
          {
            title: this.$i18n.t('m.AC_Rate'),
            render: (h, params) => {
              return h('span', this.getACRate(params.row.accepted_number, params.row.submission_number))
            }
          }
        ],
        OITableColumns: [
          {
            title: '#',
            key: '_id',
            width: 150
          },
          {
            title: this.$i18n.t('m.Title'),
            key: 'title'
          }
        ]
      }
    },
    mounted () {
      this.getContestProblems()
    },
    methods: {
      getContestProblems () {
        this.$store.dispatch('getContestProblems').then(res => {
          if (this.isAuthenticated) {
            if (this.contestRuleType === 'ACM') {
              this.addStatusColumn(this.ACMTableColumns, res.data.data)
            } else if (this.OIContestRealTimePermission) {
              this.addStatusColumn(this.ACMTableColumns, res.data.data)
            }
          }
        })
      },
      exportScores () {
        window.open('/api/class/paper/export?contest_id=' + this.$route.params.contestID)
      },
      openUnlock (row) {
        this.submissionPaper = row
        this.unlockVisible = true
        this.loadSubmissions()
        this.unlockStudents = []
      },
      unlockStudent (row) {
        api.unlockPaperSubmission(this.submissionPaper.id, row.user_id, this.$route.params.contestID).then(() => {
          this.$Message.success('已解锁，学生可重新提交')
          this.loadSubmissions()
        }, () => {})
      },
      openSubmissions (row) {
        this.submissionPaper = row
        this.submissionVisible = true
        this.loadSubmissions()
      },
      loadSubmissions () {
        this.submissionsLoading = true
        api.getContestPaperSubmissions(this.submissionPaper.id, this.$route.params.contestID).then(res => {
          this.submissionsLoading = false
          this.submissions = (res.data.data || {}).results || []
          this.unlockStudents = this.submissions
        }, () => {
          this.submissionsLoading = false
        })
      },
      unlockSubmission (row) {
        api.unlockPaperSubmission(this.submissionPaper.id, row.user_id, this.$route.params.contestID).then(() => {
          this.$Message.success('已解锁，学生可重新提交')
          this.loadSubmissions()
        }, () => {})
      },
      goPaper (row) {
        this.$router.push({path: '/class/paper/' + row.id,
          query: {contest_id: this.$route.params.contestID}})
      },
      goContestProblem (row) {
        this.$router.push({
          name: 'contest-problem-details',
          params: {
            contestID: this.$route.params.contestID,
            problemID: row._id
          }
        })
      }
    },
    computed: {
      ...mapState({
        problems: state => state.contest.contestProblems,
        contest: state => state.contest.contest
      }),
      contestPapers () {
        return (this.contest && this.contest.papers) || []
      },
      paperColumns () {
        return [
          {title: '试卷', key: 'title'},
          {title: '题数', width: 90, key: 'question_count'},
          {title: '总分', width: 90, key: 'total_score'},
          {title: '操作', width: 330, render: (h, params) => {
            const buttons = [h('Button', {
              props: {type: 'primary', size: 'small'},
              on: {click: (event) => { event.stopPropagation(); this.goPaper(params.row) }}
            }, '开始答题')]
            if (this.isContestAdmin || this.isAdminRole) {
              buttons.push(h('Button', {
                props: {size: 'small'},
                style: {marginLeft: '6px'},
                on: {click: (event) => { event.stopPropagation(); this.openSubmissions(params.row) }}
              }, '提交记录'))
              buttons.push(h('Button', {
                props: {size: 'small'},
                style: {marginLeft: '6px'},
                on: {click: (event) => { event.stopPropagation(); this.openUnlock(params.row) }}
              }, '解锁'))
            }
            return h('div', buttons)
          }}
        ]
      },
      ...mapGetters(['isAuthenticated', 'contestRuleType', 'OIContestRealTimePermission', 'isContestAdmin', 'isAdminRole'])
    }
  }
</script>

<style scoped lang="less">
  .contest-papers {
    margin-top: 20px;
    .papers-title {
      font-size: 15px;
      font-weight: 600;
      margin-bottom: 10px;
    }
  }
</style>
