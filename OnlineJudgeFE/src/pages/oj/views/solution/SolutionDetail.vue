<template>
  <div id="solution-detail">
    <Panel v-if="solution">
      <div slot="title" class="header">
        <span class="title">{{ solution.title }}</span>
        <span class="meta">
          {{ solution.author.username }}<user-title :username="solution.author.username"></user-title><span v-if="solution.author.real_name">（{{ solution.author.real_name }}）</span>
          · {{ formatTime(solution.create_time) }}
        </span>
      </div>
      <div slot="extra">
        <Button size="small" @click="goList">返回题解列表</Button>
        <Button v-if="solution.can_manage" size="small" style="margin-left: 8px"
                @click="openEdit">编辑</Button>
        <Button v-if="solution.can_manage" type="error" size="small" style="margin-left: 8px"
                @click="removeSolution">删除</Button>
      </div>

      <div class="solution-content markdown-body" v-html="rendered"></div>

      <div class="like-bar">
        <Button :type="solution.liked ? 'primary' : 'default'" icon="heart"
                :loading="liking" @click="toggleLike">
          {{ solution.liked ? '已点赞' : '点赞' }}（{{ solution.like_count }}）
        </Button>
      </div>

      <h3 class="section-title">评论（{{ comments.length }}）</h3>
      <div class="comment-editor">
        <Input v-model="commentText" type="textarea" :rows="3" placeholder="写下你的评论..."/>
        <Button type="primary" :loading="commenting" style="margin-top: 8px"
                @click="submitComment">发表评论</Button>
      </div>
      <p v-if="!comments.length" class="empty">还没有评论，来抢沙发吧。</p>
      <div v-for="comment in comments" :key="comment.id" class="comment-item">
        <div class="comment-head">
          <span class="comment-user">
            {{ comment.username }}<user-title :username="comment.username"></user-title><span v-if="comment.real_name">（{{ comment.real_name }}）</span>
          </span>
          <span class="comment-time">{{ formatTime(comment.create_time) }}</span>
          <a v-if="comment.can_delete" class="comment-delete" @click="removeComment(comment)">删除</a>
        </div>
        <p class="comment-content">{{ comment.content }}</p>
      </div>
    </Panel>

    <Modal v-model="editVisible" title="编辑题解" :mask-closable="false" width="780">
      <Input v-model="editForm.title" placeholder="题解标题" style="margin-bottom: 10px"/>
      <Input v-model="editForm.content" type="textarea" :rows="12"
             placeholder="支持 Markdown：标题、列表、代码块、链接、粗体等"/>
      <div slot="footer">
        <Button @click="editVisible = false">取消</Button>
        <Button type="primary" :loading="saving" @click="saveEdit">保存</Button>
      </div>
    </Modal>
  </div>
</template>

<script>
  import api from '@oj/api'
  import {renderMarkdown} from '@/utils/markdown'

  export default {
    name: 'solution-detail',
    data () {
      return {
        solution: null,
        comments: [],
        liking: false,
        commenting: false,
        commentText: '',
        editVisible: false,
        saving: false,
        editForm: {title: '', content: ''}
      }
    },
    computed: {
      rendered () {
        return this.solution ? renderMarkdown(this.solution.content) : ''
      }
    },
    mounted () {
      this.load()
    },
    methods: {
      load () {
        api.getSolution(this.$route.params.solutionId).then(res => {
          this.solution = res.data.data
          this.comments = res.data.data.comments || []
        }, () => {
          this.$router.push({name: 'problem-list'})
        })
      },
      goList () {
        if (this.solution) {
          this.$router.push({
            name: 'problem-solutions',
            params: {problemID: this.solution.problem__id}
          })
        }
      },
      toggleLike () {
        this.liking = true
        api.likeSolution(this.solution.id).then(res => {
          this.solution.liked = res.data.data.liked
          this.solution.like_count = res.data.data.like_count
          this.liking = false
        }, () => {
          this.liking = false
        })
      },
      submitComment () {
        const content = this.commentText.trim()
        if (!content) {
          this.$error('评论内容不能为空')
          return
        }
        this.commenting = true
        api.createSolutionComment({
          solution_id: this.solution.id,
          content
        }).then(() => {
          this.commenting = false
          this.commentText = ''
          this.$info('评论成功')
          this.load()
        }, () => {
          this.commenting = false
        })
      },
      removeComment (comment) {
        api.deleteSolutionComment(comment.id).then(() => {
          this.$info('已删除')
          this.load()
        }, () => {})
      },
      openEdit () {
        this.editForm = {title: this.solution.title, content: this.solution.content}
        this.editVisible = true
      },
      saveEdit () {
        if (!this.editForm.title || !this.editForm.title.trim()) {
          this.$warning('标题不能为空')
          return
        }
        this.saving = true
        api.updateSolution({
          id: this.solution.id,
          title: this.editForm.title,
          content: this.editForm.content
        }).then(res => {
          this.saving = false
          this.editVisible = false
          this.solution = res.data.data
          this.$info('题解已更新')
        }, () => {
          this.saving = false
        })
      },
      removeSolution () {
        api.deleteSolution(this.solution.id).then(() => {
          this.$info('题解已删除')
          this.goList()
        }, () => {})
      },
      formatTime (value) {
        return value ? new Date(value).toLocaleString() : ''
      }
    }
  }
</script>

<style lang="less" scoped>
  #solution-detail {
    .header {
      .title {
        font-size: 18px;
        font-weight: 600;
      }
      .meta {
        color: #80848f;
        margin-left: 10px;
        font-size: 13px;
      }
    }
    .solution-content {
      line-height: 1.8;
      font-size: 14px;
      color: #333;
      margin-bottom: 18px;
      :deep(.md-code) {
        background: #f8f8f9;
        border: 1px solid #e8eaec;
        padding: 10px;
        overflow: auto;
      }
      :deep(code) {
        background: #f4f4f5;
        padding: 1px 4px;
        border-radius: 3px;
      }
      :deep(blockquote) {
        border-left: 4px solid #dcdee2;
        margin: 0;
        padding-left: 12px;
        color: #666;
      }
    }
    .like-bar {
      border-top: 1px solid #e8eaec;
      padding-top: 14px;
      margin-top: 10px;
    }
    .section-title {
      margin: 24px 0 10px;
      color: #17233d;
    }
    .comment-editor {
      margin-bottom: 18px;
    }
    .comment-item {
      border-top: 1px solid #f0f0f0;
      padding: 10px 0;
    }
    .comment-head {
      display: flex;
      align-items: center;
      color: #80848f;
      font-size: 13px;
      .comment-user {
        color: #2d8cf0;
        margin-right: 12px;
      }
      .comment-time {
        margin-right: 12px;
      }
      .comment-delete {
        color: #ed4014;
      }
    }
    .comment-content {
      margin: 6px 0 0;
      color: #333;
      white-space: pre-wrap;
    }
    .empty {
      color: #80848f;
      text-align: center;
      padding: 20px 0;
    }
  }
</style>
