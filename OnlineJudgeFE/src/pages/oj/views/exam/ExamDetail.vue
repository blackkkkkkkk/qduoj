<template>
  <div class="flex-container">
    <div id="main">
      <Panel shadow>
        <div slot="title">
          <a class="back" @click="$router.back()"><Icon type="ios-arrow-back"></Icon> 返回</a>
          <span class="title">{{ exam.title }}</span>
          <Tag :color="statusInfo.color">{{ statusInfo.text }}</Tag>
        </div>
        <div class="exam-meta">
          考试时间：{{ formatTime(exam.start_time) }} ~ {{ formatTime(exam.end_time) }}
          <span v-if="exam.duration"> · 限时 {{ exam.duration }} 分钟</span>
          <span> · 发起人：{{ exam.created_by }}<user-title :username="exam.created_by"></user-title></span>
        </div>
        <p class="description markdown-body" v-if="exam.description" v-html="exam.description"></p>

        <h3 class="section-title">考试试卷</h3>
        <Table :columns="paperColumns" :data="exam.papers || []" disabled-hover></Table>

        <h3 class="section-title">我的考试记录</h3>
        <Table :columns="recordColumns" :data="exam.my_submissions || []" disabled-hover></Table>
      </Panel>
    </div>
  </div>
</template>

<script>
  import api from '@oj/api'
  import time from '@/utils/time'

  export default {
    name: 'ExamDetail',
    data () {
      return {
        exam: {},
        paperColumns: [
          {title: '试卷', key: 'title'},
          {title: '题数', width: 100, key: 'question_count'},
          {title: '总分', width: 100, key: 'total_score'},
          {
            title: '操作',
            width: 140,
            render: (h, params) => h('Button', {
              props: {type: 'primary', size: 'small'},
              on: {click: () => this.enterExam(params.row)}
            }, '开始考试')
          }
        ],
        recordColumns: [
          {title: '试卷', width: 300, render: (h, params) => h('span', this.paperTitle(params.row.paper_id))},
          {title: '提交时间', render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '得分', width: 120, render: (h, params) => h('span', params.row.score)}
        ]
      }
    },
    computed: {
      statusInfo () {
        if (!this.exam.status) {
          return {text: '', color: 'default'}
        }
        if (this.exam.status === 'ongoing') {
          return {text: '进行中', color: 'green'}
        }
        if (this.exam.status === 'upcoming') {
          return {text: '即将开始', color: 'blue'}
        }
        return {text: '已结束', color: 'default'}
      }
    },
    mounted () {
      this.loadExam()
    },
    methods: {
      loadExam () {
        api.getExam(this.$route.params.examID).then(res => {
          this.exam = res.data.data || {}
        }, () => {
          this.$Message.error('考试不存在')
          this.$router.push({name: 'exam-list'})
        })
      },
      formatTime (value) {
        return value ? time.utcToLocal(value) : ''
      },
      paperTitle (paperId) {
        const paper = (this.exam.papers || []).find(item => item.id === paperId)
        return paper ? paper.title : ('试卷 ' + paperId)
      },
      enterExam (row) {
        this.$router.push({
          path: '/class/paper/' + row.id,
          query: {exam_id: this.$route.params.examID}
        })
      }
    }
  }
</script>

<style scoped lang="less">
  #main {
    flex: auto;
  }
  .back {
    margin-right: 10px;
  }
  .title {
    font-size: 16px;
    font-weight: 600;
  }
  .exam-meta {
    color: #80848f;
    font-size: 12px;
    margin-bottom: 12px;
  }
  .section-title {
    margin: 18px 0 10px;
    font-size: 15px;
    font-weight: 600;
  }
</style>
