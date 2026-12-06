<template>
  <div class="view">
    <Panel title="考试管理">
      <div slot="extra">
        <el-button type="primary" size="small" @click="openCreate">新建考试</el-button>
      </div>
      <el-table :data="exams" v-loading="loading">
        <el-table-column prop="title" label="标题"></el-table-column>
        <el-table-column prop="start_time" label="开始时间" width="180"></el-table-column>
        <el-table-column prop="end_time" label="结束时间" width="180"></el-table-column>
        <el-table-column label="状态" width="100">
          <template slot-scope="{row}">
            <el-tag :type="row.status === 'ongoing' ? 'success' : (row.status === 'upcoming' ? 'warning' : 'info')">
              {{ row.status === 'ongoing' ? '进行中' : (row.status === 'upcoming' ? '即将开始' : '已结束') }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160">
          <template slot-scope="{row}">
            <el-button size="mini" @click="openEdit(row)">编辑</el-button>
            <el-button size="mini" type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        class="page"
        layout="prev, pager, next"
        :total="total"
        :page-size="limit"
        :current-page.sync="page"
        @current-change="loadExams"
      ></el-pagination>
    </Panel>

    <el-dialog :title="editId ? '编辑考试' : '新建考试'" :visible.sync="dialogVisible" width="60%">
      <el-form label-position="top">
        <el-form-item label="考试标题" required>
          <el-input v-model="form.title"></el-input>
        </el-form-item>
        <el-form-item label="考试说明">
          <el-input v-model="form.description" type="textarea" :rows="3"></el-input>
        </el-form-item>
        <el-form-item label="开始时间">
          <el-date-picker v-model="form.start_time" type="datetime" placeholder="选择开始时间"></el-date-picker>
        </el-form-item>
        <el-form-item label="结束时间">
          <el-date-picker v-model="form.end_time" type="datetime" placeholder="选择结束时间"></el-date-picker>
        </el-form-item>
        <el-form-item label="限时（分钟，0 表示不限制）">
          <el-input-number v-model="form.duration" :min="0"></el-input-number>
        </el-form-item>
        <el-form-item label="关联试卷">
          <el-select v-model="form.paper_ids" multiple filterable style="width: 100%">
            <el-option v-for="item in papers" :key="item.id" :label="item.title" :value="item.id"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
  import api from '../../api.js'

  export default {
    name: 'ExamList',
    data () {
      return {
        exams: [],
        total: 0,
        page: 1,
        limit: 10,
        loading: false,
        dialogVisible: false,
        editId: null,
        papers: [],
        form: {title: '', description: '', start_time: null, end_time: null, duration: 0, paper_ids: []}
      }
    },
    mounted () {
      this.loadExams()
      this.loadPapers()
    },
    methods: {
      loadExams () {
        this.loading = true
        api.getAdminExams({offset: (this.page - 1) * this.limit, limit: this.limit}).then(res => {
          this.loading = false
          let data = res.data.data || {}
          this.exams = data.results || []
          this.total = data.total || 0
        }, () => {
          this.loading = false
        })
      },
      loadPapers () {
        api.getAdminPapers({limit: 100, offset: 0}).then(res => {
          this.papers = (res.data.data || {}).results || []
        }, () => {})
      },
      openCreate () {
        this.editId = null
        this.form = {title: '', description: '', start_time: null, end_time: null, duration: 0, paper_ids: []}
        this.dialogVisible = true
      },
      openEdit (row) {
        this.editId = row.id
        api.getAdminExams({id: row.id}).then(res => {
          let data = res.data.data || {}
          this.form = {
            title: data.title,
            description: data.description || '',
            start_time: data.start_time,
            end_time: data.end_time,
            duration: data.duration || 0,
            paper_ids: data.paper_ids || []
          }
          this.dialogVisible = true
        }, () => {})
      },
      formatDate (value) {
        if (!value) return ''
        if (typeof value === 'string') return value
        const pad = n => String(n).padStart(2, '0')
        return `${value.getFullYear()}-${pad(value.getMonth() + 1)}-${pad(value.getDate())} ` +
          `${pad(value.getHours())}:${pad(value.getMinutes())}:${pad(value.getSeconds())}`
      },
      save () {
        if (!this.form.title || !this.form.start_time || !this.form.end_time) {
          this.$error('请填写标题和起止时间')
          return
        }
        let data = {
          title: this.form.title,
          description: this.form.description,
          start_time: this.formatDate(this.form.start_time),
          end_time: this.formatDate(this.form.end_time),
          duration: this.form.duration,
          paper_ids: this.form.paper_ids
        }
        let func = this.editId ? 'updateExam' : 'createExam'
        if (this.editId) data.id = this.editId
        api[func](data).then(() => {
          this.dialogVisible = false
          this.loadExams()
        }, () => {})
      },
      remove (row) {
        this.$confirm('确定删除该考试吗？').then(() => {
          api.deleteExam(row.id).then(() => this.loadExams(), () => {})
        }).catch(() => {})
      }
    }
  }
</script>
