<template>
  <Row type="flex">
    <Col :span="24">
      <Panel id="class-panel" shadow>
        <div slot="title">班级</div>
        <div slot="extra" class="class-extra">
          <Input v-model="keyword" placeholder="搜索班级" style="width: 200px" @on-enter="loadAll"/>
          <Button v-if="isAdmin" type="primary" icon="plus" style="margin-left: 10px"
                  @click="openCreate">创建班级
          </Button>
        </div>

        <div v-if="invitations.length" class="invite-banner">
          <p class="invite-title">
            <Icon type="ios-mail"></Icon>
            收到 {{ invitations.length }} 个班级邀请（同意后才会加入）
          </p>
          <div v-for="inv in invitations" :key="inv.id" class="invite-row">
            <span class="invite-text">
              <b>{{ inv.class_name }}</b> 邀请你加入（邀请人：{{ inv.invited_by }}<user-title :username="inv.invited_by"></user-title>）
            </span>
            <span>
              <Button size="small" type="primary" @click="acceptInvite(inv)">同意</Button>
              <Button size="small" style="margin-left: 6px" @click="rejectInvite(inv)">拒绝</Button>
            </span>
          </div>
        </div>

        <Tabs v-model="tab">
          <TabPane label="我的班级" name="mine">
            <p v-if="myClasses.length === 0" class="empty">还没有加入任何班级</p>
            <div v-for="item in myClasses" :key="item.id" class="class-row">
              <div class="class-main">
                <span class="class-name" @click="goClass(item)">{{ item.name }}</span>
                <Tag v-if="item.my_role === 'teacher'" color="blue">教师</Tag>
                <Tag v-else color="green">学生</Tag>
                <p class="class-desc">{{ item.description }}</p>
                <p class="class-meta">
                  成员 {{ item.member_count }} · 题单 {{ item.exercise_count }} · 创建人 {{ item.created_by && item.created_by.username }}<user-title v-if="item.created_by" :username="item.created_by.username"></user-title> · 创建于 {{ item.create_time | localtime('YYYY-M-D') }}
                </p>
              </div>
              <Button type="ghost" @click="goClass(item)">进入班级</Button>
            </div>
          </TabPane>

          <TabPane label="班级广场" name="square">
            <p v-if="publicClasses.length === 0" class="empty">暂无公开班级</p>
            <div v-for="item in publicClasses" :key="item.id" class="class-row">
              <div class="class-main">
                <span class="class-name">{{ item.name }}</span>
                <Icon v-if="item.has_password" type="ios-locked-outline" size="18"></Icon>
                <p class="class-desc">{{ item.description }}</p>
                <p class="class-meta">成员 {{ item.member_count }} · 题单 {{ item.exercise_count }} · 创建人 {{ item.created_by && item.created_by.username }}<user-title v-if="item.created_by" :username="item.created_by.username"></user-title></p>
              </div>
              <Button v-if="!item.my_role" type="primary" @click="openJoin(item)">加入班级</Button>
              <Button v-else type="ghost" @click="goClass(item)">进入班级</Button>
            </div>
          </TabPane>
        </Tabs>
      </Panel>

      <Modal v-model="createVisible" title="创建班级" :mask-closable="false">
        <Form :label-width="90">
          <FormItem label="班级名称">
            <Input v-model="createForm.name" placeholder="如：2024级软工1班"/>
          </FormItem>
          <FormItem label="班级简介">
            <Input v-model="createForm.description" type="textarea" :rows="3"/>
          </FormItem>
          <FormItem label="加入密码">
            <Input v-model="createForm.join_password" placeholder="留空表示不需要密码"/>
          </FormItem>
          <FormItem label="公开班级">
            <i-switch v-model="createForm.visible"/>
            <span class="hint">公开后出现在班级广场，可被搜索到</span>
          </FormItem>
        </Form>
        <div slot="footer">
          <Button @click="createVisible = false">取消</Button>
          <Button type="primary" :loading="creating" @click="doCreate">创建</Button>
        </div>
      </Modal>

      <Modal v-model="joinVisible" title="加入班级" :mask-closable="false">
        <p class="join-title">加入「{{ joinTarget.name }}」</p>
        <Input v-if="joinTarget.has_password" v-model="joinPassword" type="password"
               placeholder="请输入加入密码"/>
        <p v-else class="hint">该班级无需密码，点击加入即可。</p>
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

  export default {
    name: 'class-list',
    data () {
      return {
        tab: 'mine',
        keyword: '',
        myClasses: [],
        publicClasses: [],
        createVisible: false,
        creating: false,
        createForm: {name: '', description: '', join_password: '', visible: true},
        joinVisible: false,
        joining: false,
        joinTarget: {},
        joinPassword: '',
        invitations: []
      }
    },
    computed: {
      ...mapGetters(['user', 'isAuthenticated']),
      isAdmin () {
        return this.user && (this.user.admin_type === 'Admin' || this.user.admin_type === 'Super Admin')
      }
    },
    mounted () {
      this.loadAll()
      this.loadInvitations()
    },
    methods: {
      loadInvitations () {
        api.getClassInvitations().then(res => {
          this.invitations = res.data.data
        }, () => {})
      },
      acceptInvite (inv) {
        api.acceptClassInvitation(inv.id).then(() => {
          this.$info('已加入「' + inv.class_name + '」')
          this.loadInvitations()
          this.loadAll()
        }, () => {})
      },
      rejectInvite (inv) {
        api.rejectClassInvitation(inv.id).then(() => {
          this.$info('已拒绝邀请')
          this.loadInvitations()
        }, () => {})
      },
      loadAll () {
        api.getMyClasses({keyword: this.keyword}).then(res => {
          this.myClasses = res.data.data
        }, () => {})
        api.getPublicClasses({keyword: this.keyword, limit: 100}).then(res => {
          this.publicClasses = res.data.data.results
        }, () => {})
      },
      goClass (item) {
        this.$router.push({name: 'class-details', params: {classId: item.id}})
      },
      openCreate () {
        this.createForm = {name: '', description: '', join_password: '', visible: true}
        this.createVisible = true
      },
      doCreate () {
        if (!this.createForm.name.trim()) {
          this.$error('请填写班级名称')
          return
        }
        this.creating = true
        api.createClass(this.createForm).then(res => {
          this.creating = false
          this.createVisible = false
          this.$router.push({name: 'class-details', params: {classId: res.data.data.id}})
        }, () => {
          this.creating = false
        })
      },
      openJoin (item) {
        this.joinTarget = item
        this.joinPassword = ''
        this.joinVisible = true
      },
      doJoin () {
        this.joining = true
        api.joinClass({class_id: this.joinTarget.id, password: this.joinPassword}).then(() => {
          this.joining = false
          this.joinVisible = false
          this.$info('加入成功')
          this.$router.push({name: 'class-details', params: {classId: this.joinTarget.id}})
        }, () => {
          this.joining = false
        })
      }
    },
    watch: {
      tab () {
        this.loadAll()
      }
    }
  }
</script>

<style lang="less" scoped>
  #class-panel {
    .class-extra {
      display: flex;
      align-items: center;
    }
    .invite-banner {
      background: #f0f7ff;
      border: 1px solid #b3d8ff;
      border-radius: 4px;
      padding: 10px 14px;
      margin-bottom: 14px;
      .invite-title {
        color: #2d8cf0;
        margin-bottom: 8px;
      }
      .invite-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 6px 0;
        border-top: 1px dashed #d6e8ff;
      }
      .invite-text {
        color: #515a6e;
      }
    }
    .empty {
      text-align: center;
      color: #80848f;
      padding: 30px 0;
    }
    .class-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 18px 8px;
      border-bottom: 1px solid #eee;
      .class-main {
        flex: 1;
        min-width: 0;
      }
      .class-name {
        font-size: 17px;
        color: #2d8cf0;
        cursor: pointer;
        margin-right: 8px;
        &:hover {
          text-decoration: underline;
        }
      }
      .class-desc {
        color: #666;
        margin: 6px 0 2px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .class-meta {
        color: #999;
        font-size: 12px;
      }
    }
    .hint {
      color: #999;
      margin-left: 10px;
      font-size: 12px;
    }
    .join-title {
      margin-bottom: 12px;
    }
  }
</style>
