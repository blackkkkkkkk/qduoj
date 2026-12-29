<template>
  <div class="exercise-rank">
    <div class="rank-head">
      <Tag :color="ruleType === 'ACM' ? 'blue' : 'green'">{{ ruleType }}</Tag>
      <span class="rank-tip">
        {{ ruleType === 'ACM' ? 'ACM 赛制：按通过题数降序、总罚时升序排列' : 'OI 赛制：按总分降序排列' }}
      </span>
    </div>
    <Table :columns="columns" :data="ranks" border :loading="loading"></Table>
  </div>
</template>

<script>
  import api from '@oj/api'

  export default {
    name: 'exercise-rank',
    props: {
      exerciseId: {type: Number, required: true}
    },
    data () {
      return {
        ruleType: 'ACM',
        problems: [],
        papers: [],
        ranks: [],
        loading: false
      }
    },
    computed: {
      columns () {
        const columns = [
          {title: 'Rank', width: 80, render: (h, params) => h('span', params.row.rank)},
          {title: 'Who', width: 220, render: (h, params) => h('span', [
            params.row.username + (params.row.real_name ? '（' + params.row.real_name + '）' : ''),
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: 'Score', width: 160, render: (h, params) => {
            if (this.ruleType === 'ACM') {
              return h('span', params.row.solved + ' 题 / 罚时 ' + params.row.total_time)
            }
            return h('span', params.row.total_score + ' 分')
          }}
        ]
        this.problems.forEach(problem => {
          columns.push({
            title: problem._id,
            render: (h, params) => {
              const status = params.row.problems[problem.id] || {status: 'none'}
              if (this.ruleType === 'ACM') {
                if (status.status === 'accepted') {
                  return h('Tag', {props: {color: 'green'}},
                    status.time + ' 分钟 / ' + status.tries + ' 次')
                }
                if (status.status === 'attempted') {
                  return h('Tag', {props: {color: 'orange'}}, '尝试 ' + status.tries + ' 次')
                }
                return h('span', '—')
              }
              if (status.status === 'accepted') {
                return h('Tag', {props: {color: 'green'}}, status.score + ' 分')
              }
              if (status.status === 'attempted') {
                return h('Tag', {props: {color: 'orange'}}, '最高 ' + status.score + ' 分')
              }
              return h('span', '—')
            }
          })
        })
        this.papers.forEach(paper => {
          columns.push({
            title: paper.title,
            render: (h, params) => {
              const info = (params.row.papers || {})[paper.id] || {}
              if (info.score === null || info.score === undefined) {
                return h('span', '—')
              }
              return h('Tag', {props: {color: 'blue'}}, info.score + ' / ' + info.total_score)
            }
          })
        })
        return columns
      }
    },
    mounted () {
      this.load()
    },
    methods: {
      load () {
        this.loading = true
        api.getExerciseRank(this.exerciseId).then(res => {
          const data = res.data.data
          this.ruleType = data.rule_type
          this.problems = data.problems
          this.papers = data.papers || []
          this.ranks = data.ranks
          this.loading = false
        }, () => {
          this.loading = false
        })
      }
    }
  }
</script>

<style lang="less" scoped>
  .exercise-rank {
    .rank-head {
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      .rank-tip {
        margin-left: 10px;
        color: #80848f;
        font-size: 12px;
      }
    }
  }
</style>
