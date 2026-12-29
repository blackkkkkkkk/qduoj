<template>
  <Row type="flex">
    <Col :span="24">
      <Panel id="class-detail" shadow>
        <div slot="title">
          <span class="back" @click="$router.push({name: 'class-list'})">
            <Icon type="ios-arrow-back"></Icon> 班级
          </span>
          <span class="title-name">{{ classInfo.name }}</span>
          <Tag v-if="isTeacher" color="blue">教师</Tag>
          <Tag v-else-if="classInfo.is_member" color="green">学生</Tag>
        </div>
        <div slot="extra">
          <template v-if="isTeacher">
            <Button type="primary" icon="plus" @click="openExercise">新建题单</Button>
            <Button icon="person-add" style="margin-left: 8px" @click="openInvite">邀请学生</Button>
          </template>
          <Button v-else-if="!classInfo.is_member" type="primary" @click="openJoin">加入班级</Button>
          <Button v-else type="ghost" @click="leaveClass">退出班级</Button>
        </div>

        <p class="description" v-if="classInfo.description">{{ classInfo.description }}</p>

        <div class="class-tabs">
          <span v-if="canSeeContent" :class="{active: tab === 'exercises'}"
                @click="tab = 'exercises'">题单</span>
          <span v-if="canSeeContent" :class="{active: tab === 'members'}"
                @click="tab = 'members'">成员</span>
          <span v-if="isTeacher" :class="{active: tab === 'settings'}"
                @click="tab = 'settings'">班级设置</span>
          <span v-if="!canSeeContent" :class="{active: tab === 'guest'}"
                @click="tab = 'guest'">说明</span>
        </div>

        <div class="class-tab-body">
          <template v-if="tab === 'exercises' && canSeeContent">
            <p v-if="exercises.length === 0" class="empty">还没有题单</p>
            <Table v-else :columns="isTeacher ? exerciseColumns : exerciseColumnsStudent"
                   :data="exercises" border></Table>
          </template>

          <template v-if="tab === 'members' && canSeeContent">
            <template v-if="isTeacher && invitations.length">
              <h4 class="pending-title">待同意的邀请（{{ invitations.length }}）</h4>
              <Table :columns="invitationColumns" :data="invitations" border></Table>
              <div class="section-gap"></div>
            </template>
            <Table :columns="memberColumns" :data="members" border></Table>
          </template>

          <div v-if="tab === 'settings' && isTeacher">
            <Form :label-width="100" style="max-width: 560px">
              <FormItem label="班级名称"><Input v-model="settings.name"/></FormItem>
              <FormItem label="班级简介"><Input v-model="settings.description" type="textarea" :rows="4"/></FormItem>
              <FormItem label="加入密码"><Input v-model="settings.join_password" placeholder="留空表示不需要密码"/></FormItem>
              <FormItem label="公开班级"><i-switch v-model="settings.visible"/></FormItem>
              <FormItem>
                <Button type="primary" :loading="saving" @click="saveSettings">保存设置</Button>
                <Button type="error" style="margin-left: 10px" @click="deleteClass">删除班级</Button>
              </FormItem>
            </Form>
          </div>

          <Alert v-if="tab === 'guest' && !canSeeContent" type="info">
            加入班级后即可查看题单和成员。加入密码请向老师索取。
          </Alert>
        </div>
      </Panel>

      <Modal v-model="inviteVisible" title="邀请学生" :mask-closable="false">
        <p class="hint">每行一个用户名，可一次邀请多人。</p>
        <Input v-model="inviteText" type="textarea" :rows="6" placeholder="student1&#10;student2"/>
        <div v-if="inviteResult" class="invite-result">
          <p>已发送邀请：{{ inviteResult.invited.join('、') || '无' }}{{ inviteResult.invited.length ? '（学生同意后才会加入）' : '' }}</p>
          <p v-if="inviteResult.failed.length">
            失败：
            <span v-for="item in inviteResult.failed" :key="item.username" class="failed">
              {{ item.username }}<user-title :username="item.username"></user-title>（{{ item.reason }}）
            </span>
          </p>
        </div>
        <div slot="footer">
          <Button @click="inviteVisible = false">关闭</Button>
          <Button type="primary" :loading="inviting" @click="doInvite">邀请</Button>
        </div>
      </Modal>

      <Modal v-model="exerciseVisible" title="新建题单" :mask-closable="false" width="620">
        <Form :label-width="90">
          <FormItem label="题单名称"><Input v-model="exerciseForm.title" placeholder="如：第三周练习：动态规划"/></FormItem>
          <FormItem label="说明"><Input v-model="exerciseForm.description" type="textarea" :rows="3"/></FormItem>
          <FormItem label="规则">
            <RadioGroup v-model="exerciseForm.rule_type">
              <Radio label="ACM">ACM</Radio>
              <Radio label="OI">OI</Radio>
            </RadioGroup>
          </FormItem>
          <FormItem label="题单模式">
            <RadioGroup v-model="exerciseForm.exercise_mode">
              <Radio label="normal">普通模式（逐题提交）</Radio>
              <Radio label="contest">比赛模式（上传压缩包）</Radio>
            </RadioGroup>
          </FormItem>
          <FormItem label="开始时间">
            <DatePicker v-model="exerciseForm.start_time" type="datetime" format="yyyy-MM-dd HH:mm"
                        placeholder="开始时间"></DatePicker>
          </FormItem>
          <FormItem label="结束时间">
            <DatePicker v-model="exerciseForm.end_time" type="datetime" format="yyyy-MM-dd HH:mm"
                        placeholder="留空表示长期开放"></DatePicker>
          </FormItem>
          <FormItem label="立即发布">
            <i-switch v-model="exerciseForm.visible"/>
            <span class="hint">不发布时学生看不到，可在题单页随时发布</span>
          </FormItem>
        </Form>
        <div slot="footer">
          <Button @click="exerciseVisible = false">取消</Button>
          <Button type="primary" :loading="savingExercise" @click="createExercise">创建</Button>
        </div>
      </Modal>

      <Modal v-model="joinVisible" title="加入班级" :mask-closable="false">
        <p>加入「{{ classInfo.name }}」</p>
        <Input v-if="classInfo.has_password" v-model="joinPassword" type="password" placeholder="请输入加入密码"/>
        <div slot="footer">
          <Button @click="joinVisible = false">取消</Button>
          <Button type="primary" :loading="joining" @click="doJoin">加入</Button>
        </div>
      </Modal>
    </Col>
  </Row>
</template>

<script>
  import api from '@oj/api'
  import {mapGetters} from 'vuex'

  const STATUS = {
    not_start: {text: '未开始', color: 'default'},
    underway: {text: '进行中', color: 'green'},
    ended: {text: '已结束', color: 'red'}
  }

  export default {
    name: 'class-detail',
    data () {
      return {
        classInfo: {},
        exercises: [],
        members: [],
        tab: 'exercises',
        inviteVisible: false,
        inviteText: '',
        inviteResult: null,
        inviting: false,
        exerciseVisible: false,
        savingExercise: false,
        exerciseForm: {},
        joinVisible: false,
        joinPassword: '',
        joining: false,
        saving: false,
        settings: {},
        exerciseColumns: [
          {title: '题单', key: 'title', render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.goExercise(params.row)}
          }, params.row.title)},
          {title: '规则', key: 'rule_type', width: 80},
          {title: '开始时间', width: 170, render: (h, params) => h('span', this.formatTime(params.row.start_time))},
          {title: '状态', width: 100, render: (h, params) => {
            const status = STATUS[params.row.status] || STATUS.underway
            return h('Tag', {props: {color: status.color}}, status.text)
          }},
          {title: '题目数', key: 'problem_count', width: 90},
          {title: '发布', width: 90, render: (h, params) => h('Tag', {
            props: {color: params.row.visible ? 'green' : 'default'}
          }, params.row.visible ? '已发布' : '草稿')},
          {title: '操作', width: 200, render: (h, params) => h('div', [
            h('Button', {
              props: {size: 'small'},
              on: {click: () => this.togglePublish(params.row)}
            }, params.row.visible ? '撤回' : '发布'),
            h('Button', {
              props: {size: 'small', type: 'error'},
              style: {marginLeft: '6px'},
              on: {click: () => this.removeExercise(params.row)}
            }, '删除')
          ])}
        ],
        exerciseColumnsStudent: [
          {title: '题单', key: 'title', render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.goExercise(params.row)}
          }, params.row.title)},
          {title: '规则', key: 'rule_type', width: 80},
          {title: '开始时间', width: 170, render: (h, params) => h('span', this.formatTime(params.row.start_time))},
          {title: '状态', width: 100, render: (h, params) => {
            const status = STATUS[params.row.status] || STATUS.underway
            return h('Tag', {props: {color: status.color}}, status.text)
          }},
          {title: '题目数', key: 'problem_count', width: 90}
        ],
        memberColumns: [
          {title: '用户名', render: (h, params) => h('span', [
            params.row.username,
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '姓名', key: 'real_name'},
          {title: '角色', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.is_teacher ? 'blue' : 'green'}
          }, params.row.is_teacher ? '教师' : '学生')},
          {title: '加入时间', width: 180, render: (h, params) => h('span', this.formatTime(params.row.join_time))},
          {title: '题解权限', width: 110, render: (h, params) => params.row.can_publish_solution
            ? h('Tag', {props: {color: 'purple'}}, '可发布')
            : h('span', '—')},
          {title: '操作', width: 330, render: (h, params) => {
            if (!this.isTeacher || params.row.user_id === this.classInfo.created_by.id) {
              return h('span', '—')
            }
            return h('div', [
              h('Button', {
                props: {size: 'small'},
                on: {click: () => this.setRole(params.row, params.row.role === 'student' ? 'teacher' : 'student')}
              }, params.row.role === 'student' ? '设为助教' : '设为学生'),
              h('Button', {
                props: {size: 'small', type: 'primary'},
                style: {marginLeft: '6px'},
                on: {click: () => this.setSolutionPermission(params.row, !params.row.can_publish_solution)}
              }, params.row.can_publish_solution ? '撤销题解' : '授予题解'),
              h('Button', {
                props: {size: 'small', type: 'error'},
                style: {marginLeft: '6px'},
                on: {click: () => this.removeMember(params.row)}
              }, '移除')
            ])
          }}
        ],
        invitations: [],
        invitationColumns: [
          {title: '用户名', render: (h, params) => h('span', [
            params.row.username,
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '姓名', key: 'real_name'},
          {title: '邀请时间', width: 180, render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '操作', width: 120, render: (h, params) => h('Button', {
            props: {size: 'small'},
            on: {click: () => this.cancelInvitation(params.row)}
          }, '撤销邀请')}
        ]
      }
    },
    computed: {
      ...mapGetters(['user']),
      isTeacher () {
        return !!this.classInfo.can_manage
      },
      canSeeContent () {
        return !!this.classInfo.is_member || this.isTeacher
      }
    },
    mounted () {
      this.loadClass()
    },
    watch: {
      '$route' (to, from) {
        if (to.name === 'class-details' && to.params.classId !== from.params.classId) {
          this.loadClass()
        }
      }
    },
    methods: {
      loadClass () {
        api.getClassDetail(this.$route.params.classId).then(res => {
          this.classInfo = res.data.data
          this.settings = {
            id: this.classInfo.id,
            name: this.classInfo.name,
            description: this.classInfo.description,
            join_password: this.classInfo.join_password || '',
            visible: this.classInfo.visible
          }
          if (this.classInfo.is_member || this.classInfo.can_manage) {
            this.loadExercises()
            this.loadMembers()
            this.tab = 'exercises'
            if (this.classInfo.can_manage) {
              this.loadInvitations()
            }
          } else {
            this.tab = 'guest'
          }
        }, () => {
          this.$router.push({name: 'class-list'})
        })
      },
      loadExercises () {
        api.getClassExercises(this.classInfo.id).then(res => {
          this.exercises = res.data.data
        }, () => {})
      },
      loadMembers () {
        api.getClassMembers(this.classInfo.id).then(res => {
          this.members = res.data.data
        }, () => {})
      },
      loadInvitations () {
        api.getClassInvitations({class_id: this.classInfo.id}).then(res => {
          this.invitations = res.data.data
        }, () => {})
      },
      cancelInvitation (row) {
        this.$Modal.confirm({
          title: '撤销邀请',
          content: `确定撤销对 ${this.$usernameWithTitle(row.username)} 的邀请？`,
          onOk: () => {
            api.cancelClassInvitation(row.id).then(() => {
              this.loadInvitations()
            }, () => {})
          }
        })
      },
      formatTime (value) {
        if (!value) return '长期开放'
        return new Date(value).toLocaleString()
      },
      goExercise (row) {
        this.$router.push({name: 'class-exercise', params: {exerciseId: row.id}})
      },
      openInvite () {
        this.inviteText = ''
        this.inviteResult = null
        this.inviteVisible = true
      },
      doInvite () {
        const usernames = this.inviteText.split('\n').map(item => item.trim()).filter(item => item)
        if (!usernames.length) {
          this.$error('请输入用户名')
          return
        }
        this.inviting = true
        api.addClassMembers({class_id: this.classInfo.id, usernames}).then(res => {
          this.inviting = false
          this.inviteResult = res.data.data
          this.loadInvitations()
        }, () => {
          this.inviting = false
        })
      },
      openExercise () {
        this.exerciseForm = {
          class_id: this.classInfo.id,
          title: '',
          description: '',
          rule_type: 'ACM',
          exercise_mode: 'normal',
          start_time: new Date(),
          end_time: null,
          visible: true,
          real_time_rank: true
        }
        this.exerciseVisible = true
      },
      createExercise () {
        if (!this.exerciseForm.title.trim()) {
          this.$error('请填写题单名称')
          return
        }
        const data = Object.assign({}, this.exerciseForm, {
          start_time: this.exerciseForm.start_time ? new Date(this.exerciseForm.start_time).toISOString() : null,
          end_time: this.exerciseForm.end_time ? new Date(this.exerciseForm.end_time).toISOString() : null
        })
        this.savingExercise = true
        api.createExercise(data).then(res => {
          this.savingExercise = false
          this.exerciseVisible = false
          this.$router.push({name: 'class-exercise', params: {exerciseId: res.data.data.id}})
        }, () => {
          this.savingExercise = false
        })
      },
      saveSettings () {
        this.saving = true
        api.updateClass(this.settings).then(() => {
          this.saving = false
          this.$info('已保存')
          this.loadClass()
        }, () => {
          this.saving = false
        })
      },
      deleteClass () {
        this.$Modal.confirm({
          title: '删除班级',
          content: '删除后班级、题单和成员都会消失，确定继续？',
          onOk: () => {
            api.deleteClass(this.classInfo.id).then(() => {
              this.$router.push({name: 'class-list'})
            }, () => {})
          }
        })
      },
      openJoin () {
        this.joinPassword = ''
        this.joinVisible = true
      },
      doJoin () {
        this.joining = true
        api.joinClass({class_id: this.classInfo.id, password: this.joinPassword}).then(() => {
          this.joining = false
          this.joinVisible = false
          this.$info('加入成功')
          this.loadClass()
        }, () => {
          this.joining = false
        })
      },
      leaveClass () {
        this.$Modal.confirm({
          title: '退出班级',
          content: '确定退出该班级？',
          onOk: () => {
            api.leaveClass(this.classInfo.id).then(() => {
              this.$router.push({name: 'class-list'})
            }, () => {})
          }
        })
      },
      togglePublish (row) {
        api.updateExercise({
          id: row.id,
          title: row.title,
          description: row.description,
          rule_type: row.rule_type,
          start_time: row.start_time,
          end_time: row.end_time,
          visible: !row.visible,
          real_time_rank: row.real_time_rank
        }).then(() => {
          this.loadExercises()
        }, () => {})
      },
      removeExercise (row) {
        this.$Modal.confirm({
          title: '删除题单',
          content: `确定删除「${row.title}」？`,
          onOk: () => {
            api.deleteExercise(row.id).then(() => this.loadExercises(), () => {})
          }
        })
      },
      setRole (row, role) {
        api.updateClassMember({class_id: this.classInfo.id, user_id: row.user_id, role}).then(() => {
          this.loadMembers()
        }, () => {})
      },
      setSolutionPermission (row, allowed) {
        api.setMemberSolutionPermission({
          class_id: this.classInfo.id,
          user_id: row.user_id,
          allowed
        }).then(() => {
          this.$info(allowed ? '已授予题解发布权限' : '已撤销题解发布权限')
          this.loadMembers()
        }, () => {})
      },
      removeMember (row) {
        this.$Modal.confirm({
          title: '移除成员',
          content: `确定把 ${this.$usernameWithTitle(row.username)} 移出班级？`,
          onOk: () => {
            api.removeClassMember(this.classInfo.id, row.user_id).then(() => {
              this.loadMembers()
            }, () => {})
          }
        })
      }
    }
  }
</script>

<style lang="less" scoped>
  #class-detail {
    .back {
      cursor: pointer;
      color: #80848f;
      margin-right: 10px;
      &:hover {
        color: #2d8cf0;
      }
    }
    .title-name {
      font-size: 18px;
      margin-right: 8px;
    }
    .description {
      color: #666;
      margin-bottom: 10px;
      white-space: pre-wrap;
    }
    .empty {
      text-align: center;
      color: #80848f;
      padding: 30px 0;
    }
    .class-tabs {
      border-bottom: 1px solid #e8eaec;
      margin-bottom: 16px;
      span {
        display: inline-block;
        padding: 8px 16px;
        cursor: pointer;
        color: #515a6e;
        &.active {
          color: #2d8cf0;
          border-bottom: 2px solid #2d8cf0;
        }
      }
    }
    .hint {
      color: #999;
      font-size: 12px;
      margin-left: 10px;
    }
    .invite-result {
      margin-top: 10px;
      p {
        margin-bottom: 4px;
      }
      .failed {
        color: #ed4014;
        margin-right: 8px;
      }
    }
  }
</style>
