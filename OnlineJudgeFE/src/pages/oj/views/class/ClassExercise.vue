<template>
  <Row type="flex">
    <Col :span="24">
      <Panel id="exercise-detail" shadow>
        <div slot="title">
          <span class="back" @click="goClass">{{ exercise.class_name }}</span>
          <Icon type="ios-arrow-forward"></Icon>
          <span class="title-name">{{ exercise.title }}</span>
          <Tag :color="statusInfo.color">{{ statusInfo.text }}</Tag>
          <Tag v-if="exercise.exercise_mode === 'contest'" color="purple">比赛模式</Tag>
          <Tag v-if="!exercise.visible" color="default">草稿</Tag>
        </div>
        <div slot="extra" v-if="exercise.can_manage">
          <Button type="primary" icon="plus" @click="openPicker">添加题目</Button>
          <Button style="margin-left: 8px" @click="openEdit">编辑</Button>
          <Button style="margin-left: 8px" @click="togglePublish">{{ exercise.visible ? '撤回' : '发布' }}</Button>
          <Button type="error" style="margin-left: 8px" @click="removeExercise">删除</Button>
        </div>

        <div class="exercise-meta">
          <span>规则：{{ exercise.rule_type }}</span>
          <span>开始：{{ formatTime(exercise.start_time) }}</span>
          <span>结束：{{ exercise.end_time ? formatTime(exercise.end_time) : '长期开放' }}</span>
          <span>题目数：{{ problems.length }}</span>
          <a class="switch" @click="$router.push({name: 'class-details', params: {classId: exercise.class_id}})">返回班级</a>
        </div>

        <p class="description" v-if="exercise.description">{{ exercise.description }}</p>

        <div class="class-tabs">
          <span :class="{active: view === 'problems'}" @click="view = 'problems'">题目</span>
          <span :class="{active: view === 'status'}" @click="view = 'status'">状态</span>
          <span :class="{active: view === 'rank'}" @click="view = 'rank'">榜单</span>
          <span :class="{active: view === 'messages'}" @click="view = 'messages'">留言</span>
        </div>

        <template v-if="view === 'problems'">
          <template v-if="exercise.exercise_mode === 'contest'">
            <Alert type="info" show-icon>
              <p><b>CSP 复赛提交规范：</b></p>
              <p>1. 压缩包内可放在以准考证号命名的文件夹中（如 <b>BJ-001/</b>），每题一个源文件；</p>
              <p>2. 文件名 = 题目 ID + 扩展名（如 <b>Z1012.cpp</b>，注意大小写）；</p>
              <p>3. C/C++ 必须使用文件输入输出：
                <b>freopen("Z1012.in", "r", stdin); freopen("Z1012.out", "w", stdout);</b>，
                文件名必须与题目 ID 一致，未检测到或文件名不符会被拒绝；</p>
              <p>4. 只提交会做的题，多余文件会被忽略，请删除无关文件。</p>
            </Alert>
            <template v-if="exercise.can_manage || packageRecords.length === 0">
              <div class="package-upload">
                <input type="file" accept=".zip" ref="packageInput" @change="onPackageFileChange"/>
                <Button type="primary" :loading="packageSubmitting" @click="submitPackage">
                  上传压缩包
                </Button>
                <span class="package-hint">仅支持 .zip 压缩包</span>
              </div>
            </template>
            <Alert v-else type="warning" show-icon>
              你已提交过压缩包，每人只能提交一次。
            </Alert>
            <h3 class="section-title">题目信息</h3>
            <div class="csp-table-wrap">
              <table class="csp-table">
                <thead>
                  <tr>
                    <th>题目名称</th>
                    <th>题目类型</th>
                    <th>目录</th>
                    <th>可执行文件名</th>
                    <th>输入文件名</th>
                    <th>输出文件名</th>
                    <th>每个测试点时限</th>
                    <th>内存限制</th>
                    <th>测试点数目</th>
                    <th>测试点是否等分</th>
                    <th>提交源程序文件名</th>
                    <th v-if="exercise.can_manage">对拍设置</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="p in problems" :key="p.id">
                    <td>{{ p.title }}</td>
                    <td>传统型</td>
                    <td>{{ p._id }}</td>
                    <td>{{ p._id }}</td>
                    <td>{{ p._id }}.in</td>
                    <td>{{ p._id }}.out</td>
                    <td>{{ formatSeconds(p.time_limit) }}</td>
                    <td>{{ p.memory_limit }} MB</td>
                    <td>{{ p.test_case_count }}</td>
                    <td>是</td>
                    <td>
                      C++: {{ p._id }}.cpp；C: {{ p._id }}.c；Python3: {{ p._id }}.py；Java: {{ p._id }}.java
                    </td>
                    <td v-if="exercise.can_manage">
                      <Button size="small" :type="p.bundle_mode ? 'success' : 'default'"
                              @click="openBundle(p)">{{ p.bundle_mode ? '已开启' : '设置' }}</Button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div class="package-records-head">
              <h3 class="section-title">{{ exercise.can_manage ? '提交记录' : '我的提交记录' }}</h3>
              <Button size="small" icon="ios-refresh" @click="loadPackageRecords">刷新结果</Button>
            </div>
            <Table :columns="packageColumns" :data="packageRecords" border></Table>
          </template>
          <div class="problem-toolbar">
            <Button size="small" icon="ios-copy" @click="copyProblemIds">复制题目 ID</Button>
          </div>
          <Table :columns="exercise.can_manage ? problemColumns : problemColumnsStudent"
                 :data="problems" border>
          </Table>

          <template v-if="papers.length || exercise.can_manage">
            <div class="paper-section-head">
              <h3 class="section-title">试卷</h3>
              <div>
                <Button size="small" icon="ios-copy" @click="copyPaperIds">复制试卷 ID</Button>
                <Button v-if="exercise.can_manage" type="primary" icon="plus" size="small"
                        style="margin-left: 8px" @click="openPaperPicker">添加试卷</Button>
              </div>
            </div>
            <p v-if="papers.length === 0" class="empty">还没有加入试卷，可从后台导入的全局试卷库中选择。</p>
            <Table v-else :columns="paperColumns" :data="papers" border></Table>
          </template>

          <template v-if="exercise.can_manage">
            <h3 class="section-title">完成情况</h3>
            <Table :columns="progressColumns" :data="progress" border></Table>
          </template>
        </template>

        <ExerciseStatus v-if="view === 'status' && exercise.id" :exercise-id="exercise.id"
                        :can-manage="exercise.can_manage"/>
        <ExerciseRank v-if="view === 'rank' && exercise.id" :exercise-id="exercise.id"/>

        <div v-if="view === 'messages'" class="message-panel" ref="messagePanel">
          <div class="message-form" :style="composerStyle">
            <Input v-model="messageContent" type="textarea" :rows="3" maxlength="5000" show-word-limit
                   placeholder="写下你的留言：解题思路、提问或讨论都可以…"/>
            <div class="message-form-actions">
              <Button type="primary" :loading="messageSubmitting" @click="submitMessage">发布留言</Button>
            </div>
          </div>
          <div v-if="!messages.length" class="empty">还没有留言，来发布第一条吧。</div>
          <div v-else class="message-list">
            <div v-for="msg in messages" :key="msg.id" class="message-item">
              <div class="message-main"
                   @contextmenu="openContextMenu($event, msg, false)"
                   @touchstart="onTouchStart($event, msg, false)"
                   @touchend="onTouchEnd"
                   @touchmove="cancelLongPress"
                   @touchcancel="cancelLongPress">
                <div class="message-head">
                  <span class="message-author">{{ msg.username }}<user-title :username="msg.username"></user-title></span>
                  <span v-if="msg.is_teacher" class="message-role">教师</span>
                  <span class="message-time">{{ formatTime(msg.create_time) }}</span>
                </div>
                <div class="message-content">{{ msg.content }}</div>
              </div>

              <div class="message-replies">
                <div v-for="reply in visibleReplies(msg)" :key="reply.id" class="reply-item"
                     @contextmenu="openContextMenu($event, reply, true)"
                     @touchstart="onTouchStart($event, reply, true)"
                     @touchend="onTouchEnd"
                     @touchmove="cancelLongPress"
                     @touchcancel="cancelLongPress">
                  <div class="reply-head">
                    <span class="message-author">{{ reply.username }}<user-title :username="reply.username"></user-title></span>
                    <span v-if="reply.is_teacher" class="message-role">教师</span>
                    <span class="message-time">{{ formatTime(reply.create_time) }}</span>
                  </div>
                  <div class="reply-content">{{ reply.content }}</div>
                </div>
                <div v-if="msg.replies && msg.replies.length > 2" class="reply-toggle">
                  <a @click="msg.showAllReplies = !msg.showAllReplies">
                    {{ msg.showAllReplies ? '收起回复' : '展开剩余 ' + (msg.replies.length - 2) + ' 条回复' }}
                  </a>
                </div>
                <div class="reply-box">
                  <Input v-model="msg.replyContent" size="small" maxlength="5000"
                         :placeholder="'回复 ' + $usernameWithTitle(msg.username) + '...'" @on-enter="submitReply(msg)"/>
                  <Button type="primary" size="small" style="margin-left: 8px"
                          :loading="msg.replying" @click="submitReply(msg)">回复</Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </Panel>

      <Modal v-model="pickerVisible" title="添加题目" :mask-closable="false" width="760">
        <div class="picker-bar" style="margin-bottom: 10px">
          <Input v-model="problemIdsInput" style="width: 430px"
                 placeholder="按题目 ID 添加，逗号分隔，如 Z1012,Z1013"
                 @on-enter="addByProblemIds"/>
          <Button type="primary" style="margin-left: 8px" :loading="batchAdding"
                  @click="addByProblemIds">按 ID 添加</Button>
        </div>
        <div class="picker-bar">
          <Input v-model="keyword" placeholder="按题号或标题搜索公开题目" style="width: 320px"
                 @on-enter="search"/>
          <Button type="primary" style="margin-left: 8px" @click="search">搜索</Button>
          <span class="score-label">分值</span>
          <InputNumber v-model="addScore" :min="0" :max="1000" style="width: 90px"></InputNumber>
        </div>
        <Table :columns="pickerColumns" :data="pickerRows" border height="360">
        </Table>
        <div slot="footer">
          <Button @click="pickerVisible = false">关闭</Button>
        </div>
      </Modal>

      <Modal v-model="paperPickerVisible" title="添加试卷" :mask-closable="false" width="760">
        <div class="picker-bar" style="margin-bottom: 10px">
          <Input v-model="paperIdsInput" style="width: 430px"
                 placeholder="按试卷 ID 添加，逗号分隔，如 3,11"
                 @on-enter="addPapersByIds"/>
          <Button type="primary" style="margin-left: 8px" :loading="paperAdding"
                  @click="addPapersByIds">按 ID 添加</Button>
        </div>
        <div class="picker-bar">
          <Select v-model="paperCategoryId" clearable placeholder="全部分类" style="width: 180px"
                  @on-change="searchPapers">
            <Option v-for="item in paperCategories" :key="item.id" :value="item.id">{{ item.name }}</Option>
          </Select>
          <Input v-model="paperKeyword" placeholder="搜索试卷标题" style="width: 260px; margin-left: 8px"
                 @on-enter="searchPapers"/>
          <Button type="primary" style="margin-left: 8px" @click="searchPapers">搜索</Button>
        </div>
        <Table :columns="paperPickerColumns" :data="paperPickerRows" border height="360">
        </Table>
        <div slot="footer">
          <Button @click="paperPickerVisible = false">关闭</Button>
        </div>
      </Modal>

      <Modal v-model="bundleVisible" title="对拍模式（捆绑测试点）" :mask-closable="false" width="640">
        <Form :label-width="90">
          <FormItem label="开启对拍">
            <i-switch v-model="bundleForm.bundle_mode"/>
            <span class="hint">开启后，组内测试点全部通过才获得该组分</span>
          </FormItem>
          <FormItem label="捆绑分组" v-if="bundleForm.bundle_mode">
            <Input v-model="bundleForm.bundlesText" type="textarea" :rows="6"
                   placeholder="每行一组，格式：测试点编号=分值，例如：1,2=30&#10;3,4=30&#10;5=40"/>
            <p class="bundle-hint">
              本题共 {{ bundleForm.test_case_count }} 个测试点；组内任一测试点不通过，整组不得分。
            </p>
          </FormItem>
        </Form>
        <div slot="footer">
          <Button @click="bundleVisible = false">取消</Button>
          <Button type="primary" @click="saveBundle">保存</Button>
        </div>
      </Modal>

      <Modal v-model="editVisible" title="编辑题单" :mask-closable="false" width="620">
        <Form :label-width="90">
          <FormItem label="题单名称"><Input v-model="editForm.title"/></FormItem>
          <FormItem label="说明"><Input v-model="editForm.description" type="textarea" :rows="3"/></FormItem>
          <FormItem label="规则">
            <RadioGroup v-model="editForm.rule_type">
              <Radio label="ACM">ACM</Radio>
              <Radio label="OI">OI</Radio>
            </RadioGroup>
          </FormItem>
          <FormItem label="题单模式">
            <RadioGroup v-model="editForm.exercise_mode">
              <Radio label="normal">普通模式（逐题提交）</Radio>
              <Radio label="contest">比赛模式（上传压缩包）</Radio>
            </RadioGroup>
          </FormItem>
          <FormItem label="开始时间">
            <DatePicker v-model="editForm.start_time" type="datetime" format="yyyy-MM-dd HH:mm"></DatePicker>
          </FormItem>
          <FormItem label="结束时间">
            <DatePicker v-model="editForm.end_time" type="datetime" format="yyyy-MM-dd HH:mm"></DatePicker>
          </FormItem>
        </Form>
        <div slot="footer">
          <Button @click="editVisible = false">取消</Button>
          <Button type="primary" :loading="saving" @click="saveEdit">保存</Button>
        </div>
      </Modal>

      <div v-if="contextMenu.visible" class="msg-context-menu"
           :style="{left: contextMenu.x + 'px', top: contextMenu.y + 'px'}"
           @click.stop>
        <div class="msg-context-item danger" @click="confirmDeleteContext">删除</div>
      </div>
    </Col>
  </Row>
</template>

<script>
  import api from '@oj/api'
  import ExerciseStatus from './ExerciseStatus.vue'
  import ExerciseRank from './ExerciseRank.vue'

  const STATUS = {
    not_start: {text: '未开始', color: 'default'},
    underway: {text: '进行中', color: 'green'},
    ended: {text: '已结束', color: 'red'}
  }

  const RESULTS = {
    0: {text: 'AC 通过', color: 'green'},
    '-1': {text: 'WA 答案错误', color: 'red'},
    '-2': {text: 'CE 编译错误', color: 'orange'},
    1: {text: 'TLE 超时', color: 'orange'},
    2: {text: 'TLE 超时', color: 'orange'},
    3: {text: 'MLE 内存超限', color: 'orange'},
    4: {text: 'RE 运行错误', color: 'red'},
    5: {text: 'SE 系统错误', color: 'red'},
    6: {text: '等待', color: 'default'},
    7: {text: '判题中', color: 'default'},
    8: {text: '部分通过', color: 'orange'}
  }

  export default {
    name: 'class-exercise',
    components: {ExerciseStatus, ExerciseRank},
    data () {
      return {
        view: 'problems',
        messages: [],
        messageContent: '',
        messageSubmitting: false,
        composerStyle: {},
        contextMenu: {visible: false, x: 0, y: 0, target: null, isReply: false},
        longPressTimer: null,
        exercise: {},
        problems: [],
        progress: [],
        pickerVisible: false,
        keyword: '',
        addScore: 100,
        pickerRows: [],
        problemIdsInput: '',
        batchAdding: false,
        paperIdsInput: '',
        paperAdding: false,
        bundleVisible: false,
        bundleForm: {},
        editVisible: false,
        saving: false,
        editForm: {},
        problemColumns: [
          {title: '#', width: 60, render: (h, params) => h('span', params.index + 1)},
          {title: '题目', render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.goProblem(params.row)}
          }, params.row._id + ' · ' + params.row.title)},
          {title: '难度', key: 'difficulty', width: 100},
          {title: '分值', key: 'score', width: 80},
          {title: '对拍', width: 100, render: (h, params) => params.row.bundle_mode
            ? h('Tag', {props: {color: 'purple'}}, '已开启')
            : h('span', '—')},
          {title: '我的结果', width: 120, render: (h, params) => {
            const value = params.row.my_result
            if (value === null || value === undefined) {
              return h('Tag', {props: {color: 'default'}}, '未提交')
            }
            return h('Tag', {props: {color: this.resultColor(value)}}, this.resultText(value))
          }},
          {title: '操作', width: 300, render: (h, params) => h('div', [
            h('Button', {
              props: {size: 'small', disabled: params.index === 0},
              on: {click: () => this.move(params.index, -1)}
            }, '上移'),
            h('Button', {
              props: {size: 'small', disabled: params.index === this.problems.length - 1},
              style: {marginLeft: '4px'},
              on: {click: () => this.move(params.index, 1)}
            }, '下移'),
            h('Button', {
              props: {size: 'small'},
              style: {marginLeft: '4px'},
              on: {click: () => this.openBundle(params.row)}
            }, '捆绑'),
            h('Button', {
              props: {size: 'small', type: 'error'},
              style: {marginLeft: '4px'},
              on: {click: () => this.removeProblem(params.row)}
            }, '移除')
          ])}
        ],
        problemColumnsStudent: [
          {title: '#', width: 60, render: (h, params) => h('span', params.index + 1)},
          {title: '题目', render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.goProblem(params.row)}
          }, params.row._id + ' · ' + params.row.title)},
          {title: '难度', key: 'difficulty', width: 100},
          {title: '分值', key: 'score', width: 80},
          {title: '对拍', width: 100, render: (h, params) => params.row.bundle_mode
            ? h('Tag', {props: {color: 'purple'}}, '捆绑计分')
            : h('span', '—')},
          {title: '我的结果', width: 120, render: (h, params) => {
            const value = params.row.my_result
            if (value === null || value === undefined) {
              return h('Tag', {props: {color: 'default'}}, '未提交')
            }
            return h('Tag', {props: {color: this.resultColor(value)}}, this.resultText(value))
          }}
        ],
        pickerColumns: [
          {title: '题号', key: '_id', width: 100},
          {title: '标题', key: 'title'},
          {title: '难度', key: 'difficulty', width: 100},
          {title: '操作', width: 90, render: (h, params) => h('Button', {
            props: {size: 'small', type: 'primary', disabled: this.existingIds.indexOf(params.row.id) !== -1},
            on: {click: () => this.addProblem(params.row)}
          }, this.existingIds.indexOf(params.row.id) !== -1 ? '已添加' : '添加')}
        ],
        progressColumns: [
          {title: '成员', render: (h, params) => h('span', [
            params.row.username,
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '姓名', key: 'real_name'},
          {title: '角色', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.role === 'teacher' ? 'blue' : 'green'}
          }, params.row.role === 'teacher' ? '教师' : '学生')},
          {title: '解决数', key: 'solved_count', width: 100},
          {title: '已完成题目', render: (h, params) => h('span', params.row.solved.length
            ? params.row.solved.map(id => this.problemLabel(id)).join('、') : '—')}
        ],
        packageFile: null,
        packageSubmitting: false,
        packageRecords: [],
        packageTimer: null,
        packageColumns: [
          {title: '提交时间', width: 170, render: (h, params) => h('span', this.formatTime(params.row.create_time))},
          {title: '用户', width: 190, render: (h, params) => h('span', [
            params.row.username + (params.row.real_name ? '（' + params.row.real_name + '）' : ''),
            h('UserTitle', {props: {username: params.row.username}})
          ])},
          {title: '压缩包', key: 'file_name', width: 160},
          {title: '状态', width: 100, render: (h, params) => h('Tag', {
            props: {color: params.row.status === 'pending' ? 'orange' : (params.row.status === 'grading' ? 'blue' : 'green')}
          }, params.row.status === 'pending' ? '待测评' : (params.row.status === 'grading' ? '测评中' : '已测评'))},
          {title: '题目结果', render: (h, params) => h('div', params.row.items.map(item =>
            h('div', {style: {lineHeight: '26px'}}, [
              h('b', item.problem__id + ' '),
              h('span', item.filename + ' '),
              item.error
                ? h('span', {style: {color: '#ed4014'}}, item.error)
                : ((item.result === null || item.result === undefined)
                    ? h('Tag', {props: {color: 'default'}}, '待测评')
                    : h('Tag', {props: {color: this.resultColor(item.result)}}, this.resultText(item.result))),
              h('span', (item.score !== null && item.score !== undefined) ? '  ' + item.score + ' 分' : '')
            ])))},
          {title: '操作', width: 180, render: (h, params) => {
            const buttons = []
            if (this.exercise.can_manage && params.row.status === 'pending') {
              buttons.push(h('Button', {
                props: {size: 'small', type: 'primary'},
                style: {marginRight: '4px'},
                on: {click: () => this.gradePackage(params.row)}
              }, '测评'))
            }
            buttons.push(h('Button', {
              props: {size: 'small'},
              style: {marginRight: '4px'},
              on: {click: () => this.downloadPackage(params.row)}
            }, '下载'))
            if (this.exercise.can_manage) {
              buttons.push(h('Button', {
                props: {size: 'small', type: 'error'},
                on: {click: () => this.removePackage(params.row)}
              }, '删除'))
            }
            return h('div', buttons)
          }}
        ],
        papers: [],
        paperPickerVisible: false,
        paperCategories: [],
        paperCategoryId: '',
        paperKeyword: '',
        paperPickerRows: [],
        paperColumns: [
          {title: '试卷', render: (h, params) => h('a', {
            style: {color: '#2d8cf0'},
            on: {click: () => this.goPaper(params.row)}
          }, params.row.title)},
          {title: '分类', width: 120, render: (h, params) => h('span', params.row.category_name || '未分类')},
          {title: '题数', key: 'question_count', width: 80},
          {title: '总分', key: 'total_score', width: 80},
          {title: '我的成绩', width: 120, render: (h, params) => h('span',
            params.row.my_best === null || params.row.my_best === undefined
              ? '未作答' : params.row.my_best + ' / ' + params.row.total_score)},
          {title: '操作', width: 140, render: (h, params) => {
            if (this.exercise.can_manage) {
              return h('Button', {
                props: {size: 'small', type: 'error'},
                on: {click: () => this.removePaper(params.row)}
              }, '移除')
            }
            return h('Button', {
              props: {size: 'small', type: 'primary'},
              on: {click: () => this.goPaper(params.row)}
            }, '去答题')
          }}
        ],
        paperPickerColumns: [
          {title: '试卷', key: 'title'},
          {title: '分类', width: 120, render: (h, params) => h('span', params.row.category_name || '未分类')},
          {title: '题数', key: 'question_count', width: 80},
          {title: '总分', key: 'total_score', width: 80},
          {title: '操作', width: 100, render: (h, params) => h('Button', {
            props: {
              size: 'small',
              type: 'primary',
              disabled: this.papers.some(item => item.id === params.row.id)
            },
            on: {click: () => this.addPaper(params.row)}
          }, this.papers.some(item => item.id === params.row.id) ? '已添加' : '添加')}
        ]
      }
    },
    computed: {
      statusInfo () {
        return STATUS[this.exercise.status] || STATUS.underway
      },
      existingIds () {
        return this.problems.map(item => item.id)
      }
    },
    beforeDestroy () {
      this.stopPackagePolling()
      this.cancelLongPress()
      window.removeEventListener('click', this.closeContextMenu)
      window.removeEventListener('contextmenu', this.closeContextMenu, true)
      window.removeEventListener('keydown', this.onContextMenuKeydown)
      window.removeEventListener('scroll', this.closeContextMenu, true)
      window.removeEventListener('resize', this.updateComposerPosition)
    },
    mounted () {
      this.load()
      window.addEventListener('click', this.closeContextMenu)
      window.addEventListener('contextmenu', this.closeContextMenu, true)
      window.addEventListener('keydown', this.onContextMenuKeydown)
      window.addEventListener('scroll', this.closeContextMenu, true)
      window.addEventListener('resize', this.updateComposerPosition)
    },
    updated () {
      if (this.view === 'messages') {
        this.updateComposerPosition()
      }
    },
    watch: {
      '$route' () {
        this.load()
      },
      view (value) {
        if (value === 'messages') {
          this.$nextTick(() => this.updateComposerPosition())
        }
      }
    },
    methods: {
      load () {
        api.getExercise(this.$route.params.exerciseId).then(res => {
          this.exercise = res.data.data
          this.problems = this.exercise.problems || []
          this.papers = this.exercise.papers || []
          if (this.exercise.can_manage) {
            this.loadProgress()
          }
          if (this.exercise.exercise_mode === 'contest') {
            this.loadPackageRecords()
          }
          this.loadMessages()
        }, () => {
          this.$router.push({name: 'class-list'})
        })
      },
      loadMessages () {
        if (!this.exercise.id) return
        return api.getExerciseMessages(this.exercise.id).then(res => {
          const list = res.data.data.results || []
          this.messages = list.map(msg => Object.assign({}, msg, {
            replies: (msg.replies || []).map(reply => Object.assign({}, reply)),
            replyContent: '',
            replying: false,
            showAllReplies: false
          }))
          this.$nextTick(() => this.updateComposerPosition())
        }, () => {})
      },
      visibleReplies (msg) {
        const list = msg.replies || []
        return msg.showAllReplies ? list : list.slice(0, 2)
      },
      updateComposerPosition () {
        this.$nextTick(() => {
          const panel = this.$refs.messagePanel
          if (!panel) {
            if (this.composerStyle.left || this.composerStyle.width) {
              this.composerStyle = {}
            }
            return
          }
          const rect = panel.getBoundingClientRect()
          const left = rect.left + 'px'
          const width = rect.width + 'px'
          if (this.composerStyle.left === left && this.composerStyle.width === width) {
            return
          }
          this.composerStyle = {left, width}
        })
      },
      openContextMenu (event, item, isReply) {
        if (!item || !item.can_manage) return
        event.preventDefault()
        const menuWidth = 110
        const menuHeight = 44
        const x = Math.max(0, Math.min(event.clientX, window.innerWidth - menuWidth))
        const y = Math.max(0, Math.min(event.clientY, window.innerHeight - menuHeight))
        this.contextMenu = {visible: true, x, y, target: item, isReply}
      },
      closeContextMenu () {
        if (this.contextMenu.visible) {
          this.contextMenu.visible = false
        }
      },
      onContextMenuKeydown (event) {
        if (event.key === 'Escape' || event.keyCode === 27) {
          this.closeContextMenu()
        }
      },
      confirmDeleteContext () {
        const item = this.contextMenu.target
        this.contextMenu.visible = false
        if (item) this.removeMessage(item)
      },
      onTouchStart (event, item, isReply) {
        this.cancelLongPress()
        const touch = event.touches && event.touches[0]
        if (!touch) return
        this.longPressTimer = setTimeout(() => {
          this.longPressTimer = null
          if (!item || !item.can_manage) return
          const menuWidth = 110
          const menuHeight = 44
          const x = Math.max(0, Math.min(touch.clientX, window.innerWidth - menuWidth))
          const y = Math.max(0, Math.min(touch.clientY, window.innerHeight - menuHeight))
          this.contextMenu = {visible: true, x, y, target: item, isReply}
        }, 600)
      },
      cancelLongPress () {
        if (this.longPressTimer) {
          clearTimeout(this.longPressTimer)
          this.longPressTimer = null
        }
      },
      onTouchEnd (event) {
        const menuVisible = this.contextMenu.visible
        this.cancelLongPress()
        if (menuVisible && event && event.cancelable) {
          event.preventDefault()
        }
      },
      submitMessage () {
        const content = (this.messageContent || '').trim()
        if (!content) {
          this.$Message.warning('请输入留言内容')
          return
        }
        this.messageSubmitting = true
        api.createExerciseMessage({exercise_id: this.exercise.id, content}).then(() => {
          this.messageSubmitting = false
          this.messageContent = ''
          this.$info('留言已发布')
          this.loadMessages()
        }, () => {
          this.messageSubmitting = false
        })
      },
      submitReply (msg) {
        const content = (msg.replyContent || '').trim()
        if (!content) {
          this.$Message.warning('请输入回复内容')
          return
        }
        msg.replying = true
        api.createExerciseMessage({exercise_id: this.exercise.id, content, parent_id: msg.id}).then(() => {
          msg.replying = false
          msg.replyContent = ''
          this.$info('回复已发布')
          this.loadMessages().then(() => {
            const target = this.messages.find(item => item.id === msg.id)
            if (target) target.showAllReplies = true
          })
        }, () => {
          msg.replying = false
        })
      },
      removeMessage (msg) {
        let content = '确定删除这条留言吗？'
        if (!msg.parent_id && msg.replies && msg.replies.length) {
          content = '确定删除这条留言吗？其下 ' + msg.replies.length + ' 条回复也会一并删除。'
        }
        this.$Modal.confirm({
          title: '删除留言',
          content,
          onOk: () => {
            api.deleteExerciseMessage(msg.id).then(() => {
              this.$info('留言已删除')
              this.loadMessages()
            }, () => {})
          }
        })
      },
      loadProgress () {
        api.getExerciseProgress(this.exercise.id).then(res => {
          this.progress = res.data.data.members
        }, () => {})
      },
      onPackageFileChange (event) {
        this.packageFile = event.target.files[0] || null
      },
      formatSeconds (ms) {
        if (!ms) return '—'
        return (ms / 1000).toFixed(1) + ' 秒'
      },
      submitPackage () {
        if (!this.packageFile) {
          this.$error('请选择 zip 压缩包')
          return
        }
        this.packageSubmitting = true
        api.submitExercisePackage(this.exercise.id, this.packageFile).then(res => {
          this.packageSubmitting = false
          this.packageFile = null
          if (this.$refs.packageInput) this.$refs.packageInput.value = ''
          const data = res.data.data || {}
          let message = '已提交，等待教师测评'
          if (data.missing && data.missing.length) {
            message += '；未提交题目：' + data.missing.join('、')
          }
          if (data.unmatched && data.unmatched.length) {
            message += '；未匹配文件：' + data.unmatched.join('、')
          }
          this.$info(message, 8)
          this.loadPackageRecords()
          this.startPackagePolling()
        }, () => {
          this.packageSubmitting = false
        })
      },
      gradePackage (row) {
        api.gradeExercisePackage(this.exercise.id, row.id).then(() => {
          this.$info('测评已开始，请稍候')
          this.loadPackageRecords()
          this.startPackagePolling()
        }, () => {})
      },
      downloadPackage (row) {
        window.open('/api/class/exercise_package/download/?id=' + row.id)
      },
      removePackage (row) {
        this.$Modal.confirm({
          title: '删除提交记录',
          content: '删除后学生可以重新提交，压缩包文件也会一并删除，确定吗？',
          onOk: () => {
            api.deleteExercisePackage(row.id).then(() => {
              this.$info('已删除')
              this.loadPackageRecords()
            }, () => {})
          }
        })
      },
      loadPackageRecords () {
        if (!this.$store.getters.isAuthenticated) {
          this.stopPackagePolling()
          return
        }
        api.getExercisePackageSubmissions(this.exercise.id).then(res => {
          this.packageRecords = res.data.data.results || []
        }, () => {})
      },
      startPackagePolling () {
        this.stopPackagePolling()
        let count = 0
        this.packageTimer = setInterval(() => {
          count += 1
          if (!this.$store.getters.isAuthenticated) {
            this.stopPackagePolling()
            return
          }
          this.loadPackageRecords()
          if (count > 20) {
            this.stopPackagePolling()
          }
        }, 3000)
      },
      stopPackagePolling () {
        if (this.packageTimer) {
          clearInterval(this.packageTimer)
          this.packageTimer = null
        }
      },
      formatTime (value) {
        return value ? new Date(value).toLocaleString() : ''
      },
      goClass () {
        this.$router.push({name: 'class-details', params: {classId: this.exercise.class_id}})
      },
      goProblem (row) {
        const query = this.exercise.exercise_mode === 'contest'
          ? {} : {exercise_id: this.exercise.id}
        this.$router.push({name: 'problem-details', params: {problemID: row._id}, query})
      },
      resultText (value) {
        return (RESULTS[value] || RESULTS[String(value)] || {text: '未知'}).text
      },
      resultColor (value) {
        return (RESULTS[value] || RESULTS[String(value)] || {color: 'default'}).color
      },
      problemLabel (id) {
        const item = this.problems.find(problem => problem.id === id)
        return item ? item._id : id
      },
      openPicker () {
        this.keyword = ''
        this.pickerRows = []
        this.pickerVisible = true
        this.search()
      },
      search () {
        api.searchClassProblems({keyword: this.keyword, limit: 50}).then(res => {
          this.pickerRows = res.data.data.results
        }, () => {})
      },
      addProblem (row) {
        api.addExerciseProblem({exercise_id: this.exercise.id, problem_id: row.id, score: this.addScore})
          .then(() => {
            this.$info('已添加')
            this.load()
          }, () => {})
      },
      addByProblemIds () {
        const ids = (this.problemIdsInput || '').trim()
        if (!ids) {
          this.$error('请输入题目 ID，多个用逗号分隔')
          return
        }
        this.batchAdding = true
        api.batchAddExerciseProblems({exercise_id: this.exercise.id, ids}).then(res => {
          this.batchAdding = false
          const result = res.data.data
          this.$info('成功添加 ' + result.added.length + ' 道，失败 ' + result.failed.length + ' 道')
          if (result.failed.length) {
            this.$error(result.failed.map(item => item.id + '：' + item.reason).join('；'))
          }
          this.problemIdsInput = ''
          this.load()
        }, () => {
          this.batchAdding = false
        })
      },
      addPapersByIds () {
        const tokens = (this.paperIdsInput || '').split(/[,，\s]+/).filter(item => item)
        if (!tokens.length) {
          this.$error('请输入试卷 ID，多个用逗号分隔')
          return
        }
        this.paperAdding = true
        let success = 0
        let failed = 0
        const next = (index) => {
          if (index >= tokens.length) {
            this.paperAdding = false
            this.$info('成功添加 ' + success + ' 份，失败 ' + failed + ' 份')
            this.paperIdsInput = ''
            this.load()
            return
          }
          const paperId = parseInt(tokens[index], 10)
          if (!paperId) {
            failed++
            next(index + 1)
            return
          }
          api.addExercisePaper({exercise_id: this.exercise.id, paper_id: paperId}).then(() => {
            success++
          }, () => {
            failed++
          }).then(() => next(index + 1))
        }
        next(0)
      },
      copyProblemIds () {
        this.copyText(this.problems.map(item => item._id).join(','), '题目 ID ')
      },
      copyPaperIds () {
        this.copyText(this.papers.map(item => item.id).join(','), '试卷 ID ')
      },
      copyText (text, label) {
        if (!text) {
          this.$error('没有可复制的 ID')
          return
        }
        this.$copyText(text).then(() => {
          this.$info(label + '已复制')
        }, () => {
          this.$error('复制失败')
        })
      },
      openBundle (row) {
        this.bundleForm = {
          exercise_id: this.exercise.id,
          problem_id: row.id,
          bundle_mode: !!row.bundle_mode,
          bundlesText: (row.bundles || [])
            .map(item => (item.cases || []).join(',') + '=' + item.score).join('\n'),
          test_case_count: row.test_case_count || 0
        }
        this.bundleVisible = true
      },
      parseBundles (text) {
        const bundles = []
        ;(text || '').split('\n').forEach(line => {
          const trimmed = line.trim()
          if (!trimmed) return
          const matched = trimmed.match(/^([\d,，\s]+)[=＝]\s*(\d+)$/)
          if (!matched) return
          const cases = matched[1].split(/[,，\s]+/).map(item => item.trim()).filter(item => item)
          if (cases.length) {
            bundles.push({cases, score: parseInt(matched[2], 10)})
          }
        })
        return bundles
      },
      saveBundle () {
        const form = this.bundleForm
        const bundles = this.parseBundles(form.bundlesText)
        if (form.bundle_mode && bundles.length === 0) {
          this.$error('请至少配置一组捆绑测试点，格式如：1,2=30')
          return
        }
        api.setExerciseBundle({
          exercise_id: form.exercise_id,
          problem_id: form.problem_id,
          bundle_mode: !!form.bundle_mode,
          bundles: form.bundle_mode ? bundles : []
        }).then(() => {
          this.$info('已保存')
          this.bundleVisible = false
          this.load()
        }, () => {})
      },
      goPaper (row) {
        this.$router.push({
          name: 'class-paper',
          params: {paperId: row.id},
          query: {exercise_id: this.exercise.id}
        })
      },
      openPaperPicker () {
        this.paperPickerVisible = true
        this.paperKeyword = ''
        this.paperCategoryId = ''
        api.getPaperCategories().then(res => {
          this.paperCategories = res.data.data
        }, () => {})
        this.searchPapers()
      },
      searchPapers () {
        api.getExercisePaperSelector({
          keyword: this.paperKeyword,
          category_id: this.paperCategoryId || undefined,
          limit: 50
        }).then(res => {
          this.paperPickerRows = res.data.data.results
        }, () => {})
      },
      addPaper (row) {
        api.addExercisePaper({exercise_id: this.exercise.id, paper_id: row.id}).then(() => {
          this.$info('试卷已加入题单')
          this.load()
        }, () => {})
      },
      removePaper (row) {
        this.$Modal.confirm({
          title: '移除试卷',
          content: '确定从题单中移除「' + row.title + '」？',
          onOk: () => {
            api.removeExercisePaper(this.exercise.id, row.id).then(() => {
              this.load()
            }, () => {})
          }
        })
      },
      removeProblem (row) {
        api.removeExerciseProblem(this.exercise.id, row.id).then(() => {
          this.load()
        }, () => {})
      },
      move (index, direction) {
        const target = index + direction
        if (target < 0 || target >= this.problems.length) return
        const list = this.problems.slice()
        const tmp = list[index]
        list[index] = list[target]
        list[target] = tmp
        api.updateExerciseProblems({
          exercise_id: this.exercise.id,
          problems: list.map((item, order) => ({problem_id: item.id, score: item.score, order_index: order}))
        }).then(() => {
          this.load()
        }, () => {})
      },
      togglePublish () {
        api.updateExercise({
          id: this.exercise.id,
          title: this.exercise.title,
          description: this.exercise.description,
          rule_type: this.exercise.rule_type,
          start_time: this.exercise.start_time,
          end_time: this.exercise.end_time,
          visible: !this.exercise.visible,
          real_time_rank: this.exercise.real_time_rank
        }).then(() => {
          this.$info(this.exercise.visible ? '已撤回' : '已发布')
          this.load()
        }, () => {})
      },
      openEdit () {
        this.editForm = {
          id: this.exercise.id,
          title: this.exercise.title,
          description: this.exercise.description,
          rule_type: this.exercise.rule_type,
          exercise_mode: this.exercise.exercise_mode || 'normal',
          start_time: this.exercise.start_time ? new Date(this.exercise.start_time) : new Date(),
          end_time: this.exercise.end_time ? new Date(this.exercise.end_time) : null,
          visible: this.exercise.visible,
          real_time_rank: this.exercise.real_time_rank
        }
        this.editVisible = true
      },
      saveEdit () {
        const data = Object.assign({}, this.editForm, {
          start_time: this.editForm.start_time ? new Date(this.editForm.start_time).toISOString() : null,
          end_time: this.editForm.end_time ? new Date(this.editForm.end_time).toISOString() : null
        })
        this.saving = true
        api.updateExercise(data).then(() => {
          this.saving = false
          this.editVisible = false
          this.load()
        }, () => {
          this.saving = false
        })
      },
      removeExercise () {
        this.$Modal.confirm({
          title: '删除题单',
          content: '确定删除该题单？',
          onOk: () => {
            api.deleteExercise(this.exercise.id).then(() => {
              this.goClass()
            }, () => {})
          }
        })
      }
    }
  }
</script>

<style lang="less" scoped>
  #exercise-detail {
    /deep/ .ivu-card-head {
      padding-left: 24px;
      padding-right: 24px;
    }
    /deep/ .panel-title {
      padding-left: 0;
      padding-right: 0;
    }
    .back {
      cursor: pointer;
      color: #2d8cf0;
      margin-right: 6px;
    }
    .title-name {
      font-size: 18px;
      margin-right: 8px;
    }
    .class-tabs {
      border-bottom: 1px solid #e8eaec;
      margin: 12px 0 16px;
      span {
        display: inline-block;
        padding: 8px 0;
        margin-right: 24px;
        cursor: pointer;
        color: #515a6e;
        &.active {
          color: #2d8cf0;
          border-bottom: 2px solid #2d8cf0;
        }
      }
    }
    .exercise-meta {
      color: #666;
      margin-bottom: 8px;
      span {
        margin-right: 20px;
      }
      .switch {
        color: #2d8cf0;
      }
    }
    .description {
      color: #666;
      margin-bottom: 12px;
      white-space: pre-wrap;
    }
    .problem-title {
      color: #2d8cf0;
    }
    .section-title {
      margin: 22px 0 10px;
    }
    .paper-section-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-top: 22px;
      .section-title {
        margin: 0;
      }
    }
    .problem-toolbar {
      text-align: right;
      margin-bottom: 8px;
    }
    .bundle-hint {
      color: #80848f;
      font-size: 12px;
      margin-top: 6px;
    }
    .package-upload {
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 14px 0;
      input[type="file"] {
        font-size: 13px;
      }
    }
    .package-hint {
      color: #80848f;
      font-size: 12px;
    }
    .package-records-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .csp-table-wrap {
      overflow-x: auto;
      margin-bottom: 10px;
    }
    .csp-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      th, td {
        border: 1px solid #e8eaec;
        padding: 8px 10px;
        text-align: center;
        white-space: nowrap;
      }
      th {
        background: #f8f8f9;
        color: #515a6e;
        font-weight: 600;
      }
      td:first-child,
      th:first-child {
        text-align: left;
      }
      td:last-child {
        text-align: left;
      }
    }
    .picker-bar {
      display: flex;
      align-items: center;
      .score-label {
        margin: 0 8px 0 16px;
        color: #666;
      }
    }
  }

  .message-panel {
    margin-top: 12px;
    padding-bottom: 170px;
  }
  .message-form {
    position: fixed;
    left: 0;
    bottom: 16px;
    width: calc(100% - 106px);
    box-sizing: border-box;
    background: #fff;
    padding: 12px 16px;
    border-radius: 8px;
    border: 1px solid #e8eaec;
    box-shadow: 0 2px 16px rgba(0, 0, 0, 0.18);
    z-index: 900;
  }
  .message-form-actions {
    display: flex;
    align-items: center;
    margin-top: 8px;
  }
  .message-list {
    border-top: 1px solid #eee;
  }
  .message-item {
    padding: 12px 0;
    border-bottom: 1px solid #eee;
  }
  .message-head {
    display: flex;
    align-items: center;
    font-size: 13px;
    margin-bottom: 6px;
  }
  .message-author {
    font-weight: 600;
    color: #2d8cf0;
    margin-right: 6px;
  }
  .message-role {
    padding: 0 5px;
    border-radius: 3px;
    background: #e6f2ff;
    color: #2d8cf0;
    font-size: 12px;
    margin-right: 8px;
  }
  .message-time {
    color: #999;
    font-size: 12px;
  }
  .message-content {
    white-space: pre-wrap;
    word-break: break-word;
    color: #333;
    line-height: 1.7;
  }
  .message-actions {
    margin-top: 6px;
    font-size: 13px;
    a {
      margin-right: 14px;
      color: #2d8cf0;
      cursor: pointer;
      &.danger {
        color: #ed4014;
      }
    }
  }
  .message-replies {
    margin-top: 8px;
    padding-left: 14px;
    border-left: 2px solid #e8eaec;
    font-size: 12px;
    line-height: 1.35;
  }
  .reply-item {
    padding: 4px 0;
    font-size: 12px;
    line-height: 1.35;
  }
  .reply-head {
    display: flex;
    align-items: center;
    font-size: 12px;
    line-height: 1.35;
    margin-bottom: 2px;
    .message-time,
    .message-role {
      font-size: 11px;
    }
  }
  .reply-content {
    white-space: pre-wrap;
    word-break: break-word;
    color: #555;
    font-size: 12px;
    line-height: 1.35;
  }
  .reply-item .message-actions {
    font-size: 12px;
    line-height: 1.35;
    margin-top: 2px;
    a {
      margin-right: 10px;
    }
  }
  .reply-toggle {
    margin: 2px 0 0;
    font-size: 12px;
    line-height: 1.35;
    a {
      color: #2d8cf0;
      cursor: pointer;
    }
  }
  .reply-box {
    display: flex;
    align-items: center;
    margin-top: 6px;
    padding-bottom: 2px;
  }
  .msg-context-menu {
    position: fixed;
    z-index: 9999;
    min-width: 96px;
    padding: 4px 0;
    background: #fff;
    border-radius: 4px;
    border: 1px solid #e8eaec;
    box-shadow: 0 2px 10px rgba(0, 0, 0, .18);
  }
  .msg-context-item {
    padding: 6px 16px;
    font-size: 13px;
    line-height: 1.4;
    cursor: pointer;
    text-align: left;
    &:hover {
      background: #f5f7fa;
    }
    &.danger {
      color: #ed4014;
    }
  }
</style>
