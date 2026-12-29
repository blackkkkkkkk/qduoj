<template>
  <div class="flex-container">
    <div id="contest-main">
      <!--children-->
      <transition name="fadeInUp">
        <router-view></router-view>
      </transition>
      <!--children end-->
      <div class="flex-container" v-if="route_name === 'contest-details'">
        <template>
          <div id="contest-desc">
            <Panel :padding="20" shadow>
              <div slot="title">
                {{contest.title}}
              </div>
              <div slot="extra">
                <Tag type="dot" :color="countdownColor">
                  <span id="countdown">{{countdown}}</span>
                </Tag>
              </div>
              <div v-html="contest.description" class="markdown-body"></div>
              <div v-if="passwordFormVisible" class="contest-password">
                <Input v-model="contestPassword" type="password"
                       placeholder="contest password" class="contest-password-input"
                       @on-enter="checkPassword"/>
                <Button type="info" @click="checkPassword">Enter</Button>
              </div>
            </Panel>
            <Table :columns="columns" :data="contest_table" disabled-hover style="margin-bottom: 40px;"></Table>
          </div>
        </template>
      </div>

    </div>
    <div v-show="showMenu" id="contest-menu">
      <VerticalMenu @on-click="handleRoute">
        <VerticalMenu-item :route="{name: 'contest-details', params: {contestID: contestID}}">
          <Icon type="home"></Icon>
          {{$t('m.Overview')}}
        </VerticalMenu-item>

        <VerticalMenu-item :disabled="contestMenuDisabled"
                           :route="{name: 'contest-announcement-list', params: {contestID: contestID}}">
          <Icon type="chatbubble-working"></Icon>
          {{$t('m.Announcements')}}
        </VerticalMenu-item>

        <VerticalMenu-item :disabled="contestMenuDisabled"
                           :route="{name: 'contest-problem-list', params: {contestID: contestID}}">
          <Icon type="ios-photos"></Icon>
          {{$t('m.Problems')}}
        </VerticalMenu-item>

        <VerticalMenu-item v-if="(isContestAdmin || isAdminRole) && OIContestRealTimePermission"
                           :disabled="contestMenuDisabled"
                           :route="{name: 'contest-submission-list'}">
          <Icon type="navicon-round"></Icon>
          {{$t('m.Submissions')}}
        </VerticalMenu-item>

        <VerticalMenu-item v-if="(isContestAdmin || isAdminRole) && OIContestRealTimePermission"
                           :disabled="contestMenuDisabled"
                           :route="{name: 'contest-rank', params: {contestID: contestID}}">
          <Icon type="stats-bars"></Icon>
          {{$t('m.Rankings')}}
        </VerticalMenu-item>

        <VerticalMenu-item v-if="showAdminHelper"
                           :route="{name: 'acm-helper', params: {contestID: contestID}}">
          <Icon type="ios-paw"></Icon>
          {{$t('m.Admin_Helper')}}
        </VerticalMenu-item>
      </VerticalMenu>
    </div>

    <Modal v-model="submissionVisible" :title="'提交记录：' + (submissionPaper.title || '')"
           width="760" :footer-hide="true">
      <Table :columns="submissionColumns" :data="submissions"
             :loading="submissionsLoading"></Table>
    </Modal>
  </div>
</template>

<script>
  import moment from 'moment'
  import api from '@oj/api'
  import { mapState, mapGetters, mapActions } from 'vuex'
  import { types } from '@/store'
  import { CONTEST_STATUS_REVERSE, CONTEST_STATUS } from '@/utils/constants'
  import time from '@/utils/time'

  export default {
    name: 'ContestDetail',
    components: {},
    data () {
      return {
        CONTEST_STATUS: CONTEST_STATUS,
        route_name: '',
        btnLoading: false,
        contestID: '',
        contestPassword: '',
        submissionVisible: false,
        submissionsLoading: false,
        submissions: [],
        submissionPaper: {},
        submissionColumns: [
          {title: '学生', render: (h, params) => h('span', [
            params.row.username,
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '得分', width: 90, key: 'score'},
          {title: '提交时间', width: 170, render: (h, params) => h('span', new Date(params.row.create_time).toLocaleString())},
          {title: '状态', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.unlocked ? 'green' : 'orange'}
          }, params.row.unlocked ? '已解锁' : '已锁定')},
          {title: '操作', width: 100, render: (h, params) => h('Button', {
            props: {size: 'small'},
            on: {click: () => this.unlockSubmission(params.row)}
          }, '解锁')}
        ],
        paperColumns: [
          {title: '试卷', key: 'title'},
          {title: '题数', width: 90, render: (h, params) => h('span', params.row.question_count || 0)},
          {title: '总分', width: 90, render: (h, params) => h('span', params.row.total_score || 0)},
          {title: '操作', width: 220, render: (h, params) => {
            const buttons = [h('Button', {
              props: {type: 'primary', size: 'small'},
              on: {click: () => this.goPaper(params.row)}
            }, '开始答题')]
            if (this.canManage) {
              buttons.push(h('Button', {
                props: {size: 'small'},
                style: {marginLeft: '6px'},
                on: {click: () => this.openSubmissions(params.row)}
              }, '提交记录'))
            }
            return h('div', buttons)
          }}
        ],
        columns: [
          {
            title: this.$i18n.t('m.StartAt'),
            render: (h, params) => {
              return h('span', time.utcToLocal(params.row.start_time))
            }
          },
          {
            title: this.$i18n.t('m.EndAt'),
            render: (h, params) => {
              return h('span', time.utcToLocal(params.row.end_time))
            }
          },
          {
            title: this.$i18n.t('m.ContestType'),
            render: (h, params) => {
              return h('span', this.$i18n.t('m.' + params.row.contest_type ? params.row.contest_type.replace(' ', '_') : ''))
            }
          },
          {
            title: this.$i18n.t('m.Rule'),
            render: (h, params) => {
              return h('span', this.$i18n.t('m.' + params.row.rule_type))
            }
          },
          {
            title: this.$i18n.t('m.Creator'),
            render: (h, data) => {
              return h('span', [
                data.row.created_by.username,
                h('UserTitle', {props: {username: data.row.created_by.username}})
              ])
            }
          }
        ]
      }
    },
    mounted () {
      this.contestID = this.$route.params.contestID
      this.route_name = this.$route.name
      this.$store.dispatch('getContest').then(res => {
        this.changeDomTitle({title: res.data.data.title})
        this.$nextTick(() => this.guardPasswordPage())
        let data = res.data.data
        let endTime = moment(data.end_time)
        if (endTime.isAfter(moment(data.now))) {
          this.timer = setInterval(() => {
            this.$store.commit(types.NOW_ADD_1S)
          }, 1000)
        }
      })
    },
    methods: {
      ...mapActions(['changeDomTitle']),
      guardPasswordPage () {
        if (this.$route.name === 'contest-details') return
        const contest = this.contest || {}
        const needPassword = contest.contest_type && contest.contest_type !== 'Public'
        const isAdmin = this.$store.getters.isContestAdmin
        if (!needPassword || isAdmin) return
        this.$store.dispatch('getContestAccess').then(() => {
          if (!this.$store.state.contest.access) {
            this.$router.replace({name: 'contest-details',
              params: {contestID: this.contestID}})
          }
        }, () => {
          this.$router.replace({name: 'contest-details',
            params: {contestID: this.contestID}})
        })
      },
      goPaper (row) {
        this.$router.push({path: '/class/paper/' + row.id, query: {contest_id: this.contestID}})
      },
      openSubmissions (row) {
        this.submissionPaper = row
        this.submissionVisible = true
        this.loadSubmissions()
      },
      loadSubmissions () {
        this.submissionsLoading = true
        api.getContestPaperSubmissions(this.submissionPaper.id, this.contestID).then(res => {
          this.submissionsLoading = false
          this.submissions = (res.data.data || {}).results || []
        }, () => {
          this.submissionsLoading = false
        })
      },
      unlockSubmission (row) {
        api.unlockPaperSubmission(this.submissionPaper.id, row.user_id, this.contestID).then(() => {
          this.$Message.success('已解锁，学生可重新提交')
          this.loadSubmissions()
        }, () => {})
      },
      handleRoute (route) {
        this.$router.push(route)
      },
      checkPassword () {
        if (this.contestPassword === '') {
          this.$error('Password can\'t be empty')
          return
        }
        this.btnLoading = true
        api.checkContestPassword(this.contestID, this.contestPassword).then((res) => {
          this.$success('Succeeded')
          this.$store.commit(types.CONTEST_ACCESS, {access: true})
          this.btnLoading = false
        }, (res) => {
          this.btnLoading = false
        })
      }
    },
    computed: {
      canManage () {
        const user = this.$store.getters.user || {}
        const creator = (this.contest && this.contest.created_by) || {}
        return (user.id && creator.id === user.id) ||
          this.$store.getters.isAdminRole || this.$store.getters.isSuperAdmin
      },
      ...mapState({
        showMenu: state => state.contest.itemVisible.menu,
        contest: state => state.contest.contest,
        contest_table: state => [state.contest.contest],
        now: state => state.contest.now
      }),
      ...mapGetters(
        ['contestMenuDisabled', 'contestRuleType', 'contestStatus', 'countdown', 'isContestAdmin',
          'isAdminRole', 'OIContestRealTimePermission', 'passwordFormVisible']
      ),
      countdownColor () {
        if (this.contestStatus) {
          return CONTEST_STATUS_REVERSE[this.contestStatus].color
        }
      },
      showAdminHelper () {
        return this.isContestAdmin && this.contestRuleType === 'ACM'
      }
    },
    watch: {
      '$route' (newVal) {
        this.$nextTick(() => this.guardPasswordPage())
        this.route_name = newVal.name
        this.contestID = newVal.params.contestID
        this.changeDomTitle({title: this.contest.title})
      }
    },
    beforeDestroy () {
      clearInterval(this.timer)
      this.$store.commit(types.CLEAR_CONTEST)
    }
  }
</script>

<style scoped lang="less">
  pre {
    display: inline-block;
  }

  #countdown {
    font-size: 16px;
  }

  .flex-container {
    #contest-main {
      flex: 1 1;
      width: 0;
      #contest-desc {
        flex: auto;
      }
    }
    #contest-menu {
      flex: none;
      width: 210px;
      margin-left: 20px;
    }
    .contest-password {
      margin-top: 20px;
      margin-bottom: -10px;
      &-input {
        width: 200px;
        margin-right: 10px;
      }
    }
  }
</style>
