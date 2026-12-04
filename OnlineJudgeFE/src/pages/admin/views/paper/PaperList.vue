<template>
  <div class="view">
    <Panel title="试卷管理（全局试卷库）">
      <div slot="header" class="filters">
        <el-select v-model="categoryId" placeholder="全部分类" clearable style="width: 150px"
                   @change="onFilter">
          <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id"/>
        </el-select>
        <el-input v-model="keyword" placeholder="搜索试卷标题" prefix-icon="el-icon-search"
                  style="width: 220px; margin-left: 8px" @keyup.enter.native="onFilter"/>
        <el-button style="margin-left: 8px" @click="onFilter">搜索</el-button>
        <el-button type="primary" icon="el-icon-plus" style="margin-left: 8px"
                   @click="openImport">导入试卷</el-button>
        <el-button icon="el-icon-folder-opened" style="margin-left: 8px"
                   @click="openCategory">分类管理</el-button>
      </div>

      <el-table v-loading="loading" :data="papers" style="width: 100%">
        <el-table-column prop="id" label="ID" width="70"/>
        <el-table-column prop="title" label="试卷标题"/>
        <el-table-column label="分类" width="150">
          <template slot-scope="{row}">{{ row.category_name || '未分类' }}</template>
        </el-table-column>
        <el-table-column prop="question_count" label="题目数" width="90"/>
        <el-table-column prop="total_score" label="总分" width="80"/>
        <el-table-column label="创建时间" width="180">
          <template slot-scope="{row}">{{ row.create_time | localtime }}</template>
        </el-table-column>
        <el-table-column label="操作" width="240">
          <template slot-scope="{row}">
            <el-button size="mini" @click="viewPaper(row)">查看</el-button>
            <el-button size="mini" type="primary" @click="openEditPaper(row)">编辑</el-button>
            <el-button size="mini" type="danger" @click="removePaper(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="panel-options">
        <el-pagination layout="prev, pager, next" :page-size="limit" :total="total"
                       :current-page="page" @current-change="onPageChange"/>
      </div>
    </Panel>

    <el-dialog title="导入试卷" :visible.sync="importVisible" width="760px">
      <el-form label-width="90px">
        <el-form-item label="试卷标题">
          <el-input v-model="importForm.title" placeholder="如：第一单元测试卷"/>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="importForm.category_id" clearable placeholder="不分类" style="width: 240px">
            <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id"/>
          </el-select>
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="importForm.description" type="textarea" :rows="2"/>
        </el-form-item>
        <el-form-item label="导入文件">
          <input type="file" accept=".txt,.json,.zip,application/zip,application/x-zip-compressed" @change="onFileChange"/>
          <span class="hint">支持 .txt / .json / .zip（zip 内含 questions.json + images/ 图片目录）</span>
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="importForm.content" type="textarea" :rows="12"
                    placeholder="粘贴题目文本，或 JSON 数组。文本格式示例：[单选] 题干&#10;A. 选项&#10;答案：A&#10;分值：5"/>
          <div class="hint" style="margin-top: 4px">
            题干、选项、解析支持 Markdown 语法（**粗体**、`代码`、列表、代码块、链接等），显示时自动渲染
          </div>
          <el-button size="small" style="margin-top: 6px" @click="fillSample">填充示例</el-button>
        </el-form-item>
      </el-form>
      <span slot="footer">
        <el-button @click="importVisible = false">取消</el-button>
        <el-button type="primary" :loading="importing" @click="doImport">导入</el-button>
      </span>
    </el-dialog>

    <el-dialog title="试卷分类" :visible.sync="categoryVisible" width="560px">
      <div class="category-add">
        <el-input v-model="newCategory" placeholder="新分类名称" style="width: 240px"
                  @keyup.enter.native="addCategory"/>
        <el-button type="primary" @click="addCategory">添加分类</el-button>
      </div>
      <el-table :data="categories" size="small" style="margin-top: 10px">
        <el-table-column prop="name" label="分类名称"/>
        <el-table-column prop="paper_count" label="试卷数" width="100"/>
        <el-table-column label="操作" width="120">
          <template slot-scope="{row}">
            <el-button size="mini" type="danger" @click="removeCategory(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <el-dialog :title="currentPaper.title" :visible.sync="viewVisible" width="780px">
      <p class="view-meta">
        分类：{{ currentPaper.category_name || '未分类' }}　题目数：{{ currentPaper.question_count }}　
        总分：{{ currentPaper.total_score }}
      </p>
      <div v-for="(q, index) in currentPaper.questions" :key="q.id" class="q-item">
        <p class="q-title">
          <b>{{ index + 1 }}. [{{ typeText(q.question_type) }}]</b>
        </p>
        <div class="q-content" v-html="md(q.content)"></div>
        <p v-if="q.options && q.options.length" class="q-options">
          <span v-for="opt in q.options" :key="opt.key" v-html="md(opt.key + '. ' + opt.text)"></span>
        </p>
        <p class="q-answer">答案：{{ answerText(q.answer) }}</p>
        <p v-if="q.analysis" class="q-analysis">
          解析：<span v-html="md(q.analysis)"></span>
        </p>
      </div>
    </el-dialog>

    <el-dialog :title="'编辑试卷：' + (editPaper.title || '')" :visible.sync="editVisible" width="900px">
      <el-form label-width="90px">
        <el-form-item label="试卷标题"><el-input v-model="editPaper.title"/></el-form-item>
        <el-form-item label="说明">
          <el-input v-model="editPaper.description" type="textarea" :rows="2"/>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="editPaper.category_id" clearable placeholder="不分类" style="width: 240px">
            <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id"/>
          </el-select>
        </el-form-item>
        <el-form-item label="限时（分钟）">
          <el-input-number v-model="editPaper.duration" :min="0" :max="1440"/>
          <span class="hint">0 表示不限时，到时间自动交卷</span>
        </el-form-item>
      </el-form>
      <el-button type="primary" size="small" @click="savePaperInfo">保存试卷信息</el-button>
      <div class="q-list">
        <div v-for="(q, index) in editQuestions" :key="q.id" class="q-item">
          <p class="q-title">
            <b>{{ index + 1 }}. [{{ typeText(q.question_type) }}] {{ q.score }} 分</b>
            <el-button size="mini" @click="openEditQuestion(q)">编辑</el-button>
            <el-button size="mini" type="danger" @click="removeEditQuestion(q)">删除</el-button>
          </p>
          <div class="q-content" v-html="md(q.content)"></div>
        </div>
        <el-button size="small" icon="el-icon-plus" style="margin-top: 8px"
                   @click="openEditQuestion(null)">添加题目</el-button>
      </div>
    </el-dialog>

    <el-dialog :title="editQuestionForm.id ? '编辑题目' : '添加题目'"
               :visible.sync="questionVisible" width="640px">
      <el-form label-width="90px">
        <el-form-item label="题型">
          <el-select v-model="editQuestionForm.question_type">
            <el-option label="单选" value="single"/>
            <el-option label="多选" value="multiple"/>
            <el-option label="判断" value="judge"/>
            <el-option label="填空" value="fill"/>
          </el-select>
        </el-form-item>
        <el-form-item label="题面">
          <el-input v-model="editQuestionForm.content" type="textarea" :rows="5"/>
        </el-form-item>
        <el-form-item label="选项"
                      v-if="editQuestionForm.question_type === 'single' || editQuestionForm.question_type === 'multiple'">
          <el-input v-model="editQuestionForm.optionsText" type="textarea" :rows="5"
                    placeholder="每行一个选项，如 A. 选项内容"/>
        </el-form-item>
        <el-form-item label="答案">
          <el-input v-model="editQuestionForm.answerText"
                    placeholder="单选 A / 多选 AC / 判断 正确 / 填空 答案（多个用;分隔）"/>
        </el-form-item>
        <el-form-item label="分值">
          <el-input-number v-model="editQuestionForm.score" :min="1" :max="1000"/>
        </el-form-item>
        <el-form-item label="解析">
          <el-input v-model="editQuestionForm.analysis" type="textarea" :rows="3"/>
        </el-form-item>
      </el-form>
      <span slot="footer">
        <el-button @click="questionVisible = false">取消</el-button>
        <el-button type="primary" :loading="savingQuestion" @click="saveEditQuestion">保存</el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script>
  import api from '../../api'
  import {renderMarkdown} from '@/utils/markdown'

  export default {
    name: 'paper-list',
    data () {
      return {
        papers: [],
        categories: [],
        total: 0,
        page: 1,
        limit: 20,
        loading: false,
        keyword: '',
        categoryId: '',
        importVisible: false,
        importing: false,
        importForm: {title: '', description: '', category_id: '', content: ''},
        zipFile: null,
        categoryVisible: false,
        newCategory: '',
        viewVisible: false,
        currentPaper: {},
        editVisible: false,
        editPaper: {},
        editQuestions: [],
        questionVisible: false,
        editQuestionForm: {},
        savingQuestion: false
      }
    },
    mounted () {
      this.loadCategories()
      this.loadPapers()
    },
    methods: {
      md (text) {
        return renderMarkdown(text)
      },
      loadCategories () {
        api.getPaperCategories().then(res => {
          this.categories = res.data.data
        }, () => {})
      },
      loadPapers () {
        this.loading = true
        api.getAdminPapers({
          keyword: this.keyword,
          category_id: this.categoryId || undefined,
          offset: (this.page - 1) * this.limit,
          limit: this.limit
        }).then(res => {
          this.papers = res.data.data.results
          this.total = res.data.data.total
          this.loading = false
        }, () => {
          this.loading = false
        })
      },
      onPageChange (page) {
        this.page = page
        this.loadPapers()
      },
      onFilter () {
        this.page = 1
        this.loadPapers()
      },
      openImport () {
        this.importForm = {title: '', description: '', category_id: '', content: ''}
        this.zipFile = null
        this.importVisible = true
      },
      onFileChange (event) {
        const file = event.target.files[0]
        if (!file) return
        if (/\.zip$/i.test(file.name)) {
          this.zipFile = file
          if (!this.importForm.title) {
            this.importForm.title = file.name.replace(/\.zip$/i, '')
          }
          return
        }
        this.zipFile = null
        const reader = new FileReader()
        reader.onload = () => {
          this.importForm.content = reader.result
          if (!this.importForm.title) {
            this.importForm.title = file.name.replace(/\.(txt|json)$/i, '')
          }
        }
        reader.readAsText(file, 'utf-8')
      },
      fillSample () {
        this.importForm.content = '[单选] 中国的首都是？\nA. 北京\nB. 上海\nC. 广州\nD. 深圳\n' +
          '答案：A\n分值：5\n解析：首都是北京。\n\n' +
          '[多选] 以下哪些是编程语言？\nA. Python\nB. HTML\nC. Java\nD. CSS\n' +
          '答案：A,C\n分值：10\n\n' +
          '[判断] 地球是圆的。\n答案：正确\n分值：5\n\n' +
          '[填空] 1+1=__，首都是__。\n答案：2; 北京|Beijing\n分值：10'
      },
      doImport () {
        if (this.zipFile) {
          this.importing = true
          const formData = new FormData()
          formData.append('file', this.zipFile)
          if (this.importForm.title) formData.append('title', this.importForm.title.trim())
          if (this.importForm.description) formData.append('description', this.importForm.description)
          if (this.importForm.category_id) formData.append('category_id', this.importForm.category_id)
          api.importPaperZip(formData).then(res => {
            this.importing = false
            this.importVisible = false
            this.zipFile = null
            const data = res.data.data || {}
            this.$success('导入成功：' + (data.question_count || 0) + ' 道题，图片 ' +
              (data.image_count || 0) + ' 张')
            this.loadPapers()
            this.loadCategories()
            this.page = 1
          }, () => {
            this.importing = false
          })
          return
        }
        if (!this.importForm.title.trim()) {
          this.$error('请填写试卷标题')
          return
        }
        if ((this.importForm.content || '').indexOf('\u0000') >= 0) {
          this.$error('检测到二进制内容：请通过「导入文件」选择 .zip 压缩包导入，不要直接粘贴二进制')
          return
        }
        if (!this.importForm.content.trim()) {
          this.$error('请上传文件或粘贴题目内容')
          return
        }
        this.importing = true
        api.importPaper({
          title: this.importForm.title,
          description: this.importForm.description,
          category_id: this.importForm.category_id || null,
          content: this.importForm.content
        }).then(res => {
          this.importing = false
          this.importVisible = false
          this.$success('导入成功：' + res.data.data.question_count + ' 道题，共 ' +
            res.data.data.total_score + ' 分')
          this.loadPapers()
          this.loadCategories()
          this.page = 1
        }, () => {
          this.importing = false
        })
      },
      openCategory () {
        this.newCategory = ''
        this.categoryVisible = true
        this.loadCategories()
      },
      addCategory () {
        if (!this.newCategory.trim()) return
        api.createPaperCategory({name: this.newCategory.trim()}).then(() => {
          this.newCategory = ''
          this.loadCategories()
        }, () => {})
      },
      removeCategory (row) {
        this.$confirm('删除分类「' + row.name + '」？该分类下的试卷会变成未分类。', '提示',
          {type: 'warning'}).then(() => {
          api.deletePaperCategory(row.id).then(() => {
            this.loadCategories()
            this.loadPapers()
          }, () => {})
        }).catch(() => {})
      },
      viewPaper (row) {
        api.getAdminPaper(row.id).then(res => {
          this.currentPaper = res.data.data
          this.viewVisible = true
        }, () => {})
      },
      removePaper (row) {
        this.$confirm('确定删除「' + row.title + '」？已加入班级题单的引用也会失效。', '提示',
          {type: 'warning'}).then(() => {
          api.deleteAdminPaper(row.id).then(() => {
            this.$success('Deleted')
            this.loadPapers()
          }, () => {})
        }).catch(() => {})
      },
      openEditPaper (row) {
        api.getAdminPaper(row.id).then(res => {
          const data = res.data.data || {}
          this.editPaper = {
            id: data.id,
            title: data.title,
            description: data.description || '',
            category_id: data.category_id || null,
            duration: data.duration || 0
          }
          this.editQuestions = data.questions || []
          this.editVisible = true
        }, () => {})
      },
      savePaperInfo () {
        api.updateAdminPaper({
          id: this.editPaper.id,
          title: this.editPaper.title,
          description: this.editPaper.description || '',
          category_id: this.editPaper.category_id || null,
          duration: this.editPaper.duration || 0,
          visible: true
        }).then(() => {
          this.$message.success('试卷信息已保存')
          this.loadPapers()
        }, () => {})
      },
      reloadEditQuestions () {
        api.getAdminPaper(this.editPaper.id).then(res => {
          this.editQuestions = (res.data.data || {}).questions || []
          this.loadPapers()
        }, () => {})
      },
      openEditQuestion (q) {
        if (q) {
          this.editQuestionForm = {
            id: q.id,
            question_type: q.question_type,
            content: q.content,
            optionsText: (q.options || []).map(opt => opt.key + '. ' + opt.text).join('\n'),
            answerText: this.answerText(q.answer),
            score: q.score || 5,
            analysis: q.analysis || ''
          }
        } else {
          this.editQuestionForm = {
            question_type: 'single',
            content: '',
            optionsText: '',
            answerText: '',
            score: 5,
            analysis: ''
          }
        }
        this.questionVisible = true
      },
      parseQuestionOptions () {
        return (this.editQuestionForm.optionsText || '').split('\n')
          .map(line => line.trim()).filter(Boolean)
          .map((line, index) => {
            const match = line.match(/^([A-H])\s*[.、．:：]\s*(.*)$/)
            if (match) return {key: match[1], text: match[2]}
            return {key: String.fromCharCode(65 + index), text: line}
          })
      },
      saveEditQuestion () {
        const form = this.editQuestionForm
        const payload = {
          question_type: form.question_type,
          content: form.content,
          options: this.parseQuestionOptions(),
          answer: form.answerText,
          score: form.score,
          analysis: form.analysis
        }
        this.savingQuestion = true
        const request = form.id
          ? api.updateAdminPaperQuestion({id: form.id, question: payload})
          : api.addAdminPaperQuestion({paper_id: this.editPaper.id, question: payload})
        request.then(() => {
          this.savingQuestion = false
          this.questionVisible = false
          this.$message.success('已保存')
          this.reloadEditQuestions()
        }, () => {
          this.savingQuestion = false
        })
      },
      removeEditQuestion (q) {
        this.$confirm('确定删除这道题？', '删除题目', {type: 'warning'}).then(() => {
          api.deleteAdminPaperQuestion(q.id).then(() => {
            this.$message.success('已删除')
            this.reloadEditQuestions()
          }, () => {})
        }).catch(() => {})
      },
      typeText (type) {
        return {single: '单选', multiple: '多选', judge: '判断', fill: '填空'}[type] || type
      },
      answerText (value) {
        if (value === true) return '正确'
        if (value === false) return '错误'
        if (Array.isArray(value)) return value.join('、')
        return value || ''
      }
    }
  }
</script>

<style scoped lang="less">
  .filters {
    display: flex;
    align-items: center;
  }
  .hint {
    color: #999;
    font-size: 12px;
    margin-left: 8px;
  }
  .category-add {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .view-meta {
    color: #666;
    margin-bottom: 10px;
  }
  .q-item {
    border-bottom: 1px solid #eee;
    padding: 10px 0;
    img {
      max-width: 100%;
      height: auto;
      vertical-align: middle;
    }
    /deep/ .q-options img {
      max-height: 120px;
      width: auto;
    }
    .q-title {
      font-size: 14px;
      margin-bottom: 6px;
    }
    .q-options {
      color: #333;
      margin-bottom: 6px;
      :deep(p) {
        display: inline;
        margin: 0;
      }
    }
    .q-answer {
      color: #19be6b;
    }
    .q-analysis {
      color: #999;
      margin-top: 4px;
      :deep(p) {
        display: inline;
        margin: 0;
      }
    }
    .q-content {
      font-size: 14px;
      margin-bottom: 6px;
      :deep(.md-code) {
        background: #f8f8f9;
        border: 1px solid #e8eaec;
        padding: 10px;
        margin: 8px 0;
        white-space: pre-wrap;
        font-family: Consolas, Monaco, monospace;
        font-size: 13px;
      }
      :deep(code) {
        background: #f4f4f5;
        padding: 1px 4px;
        border-radius: 3px;
      }
      :deep(ul), :deep(ol) {
        padding-left: 22px;
        margin: 4px 0;
      }
    }
  }
</style>
