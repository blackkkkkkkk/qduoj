<template>
  <div class="setting-main">
    <div class="flex-container">
      <div class="ai-setting">
        <p class="section-title">AI 模型配置（仅支持 DeepSeek）</p>
        <Alert type="info" show-icon>
          只有教师可以配置，且每位教师只能配置自己的 DeepSeek API Key。密钥仅用于本人账号的「AI提示错误原因」功能。
        </Alert>
        <Form label-width="130" style="margin-top: 18px; max-width: 640px">
          <FormItem label="DeepSeek API Key">
            <Input v-model="form.ai_api_key" type="password" password placeholder="sk-...（留空表示不修改）"/>
            <p class="ai-hint" v-if="hasKey">已配置：{{ masked }}</p>
            <p class="ai-hint" v-else>尚未配置 DeepSeek API Key</p>
          </FormItem>
          <FormItem label="默认模型">
            <Select v-model="form.ai_default_model" style="width: 280px">
              <Option v-for="m in models" :key="m.name" :value="m.name">{{ m.name }} [{{ m.cost }}AI点/次]</Option>
            </Select>
            <p class="ai-hint">在提交详情页「AI提示错误原因」中会默认选中该模型，可临时切换。</p>
          </FormItem>
          <FormItem>
            <Button type="primary" :loading="saving" @click="save">保存</Button>
            <Button v-if="hasKey" type="error" ghost style="margin-left: 8px"
                    :loading="clearing" @click="clearKey">清除已保存的 Key</Button>
          </FormItem>
        </Form>
        <p class="ai-hint">AI点余额：<b>{{ points }}</b></p>
        <div class="ai-tips">
          <p>说明：</p>
          <p>1. 当前仅支持 DeepSeek 官方 API 密钥（请在 DeepSeek 开放平台申请，以 sk- 开头）。</p>
          <p>2. 关闭思考时调用 deepseek-chat；开启思考时调用 deepseek-reasoner，消耗 AI点为原价的 1.5 倍。</p>
          <p>3. API Key 只保存在你本人的账号中，其他用户无法查看或使用；保存后接口只返回掩码。</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
  import api from '@oj/api'

  export default {
    name: 'AISetting',
    data () {
      return {
        saving: false,
        clearing: false,
        hasKey: false,
        masked: '',
        points: 0,
        models: [
          {name: 'Max', cost: 5},
          {name: 'Pro', cost: 1},
          {name: 'Max_plus', cost: 6},
          {name: 'Coder_plus', cost: 8},
          {name: 'Deep_seek_v4pro', cost: 10}
        ],
        form: {
          ai_api_key: '',
          ai_default_model: 'Pro'
        }
      }
    },
    mounted () {
      this.load()
    },
    methods: {
      load () {
        api.getAISettings().then(res => {
          const data = res.data.data || {}
          this.hasKey = !!data.has_ai_api_key
          this.masked = data.ai_api_key_masked || ''
          this.points = data.ai_points !== undefined ? data.ai_points : 0
          this.form.ai_default_model = data.ai_default_model || 'Pro'
          this.form.ai_api_key = ''
          if (data.models && data.models.length) this.models = data.models
        }, () => {})
      },
      save () {
        const payload = {ai_default_model: this.form.ai_default_model}
        const key = (this.form.ai_api_key || '').trim()
        if (key) payload.ai_api_key = key
        this.saving = true
        api.updateAISettings(payload).then(res => {
          this.saving = false
          this.$success('AI 配置已保存')
          const data = res.data.data || {}
          this.hasKey = !!data.has_ai_api_key
          this.masked = data.ai_api_key_masked || ''
          this.points = data.ai_points !== undefined ? data.ai_points : this.points
          this.form.ai_api_key = ''
        }, () => {
          this.saving = false
        })
      },
      clearKey () {
        this.$Modal.confirm({
          title: '清除 DeepSeek API Key',
          content: '确定清除已保存的 API Key 吗？清除后需要使用本地规则分析。',
          onOk: () => {
            this.clearing = true
            api.updateAISettings({clear_ai_api_key: true}).then(res => {
              this.clearing = false
              this.hasKey = false
              this.masked = ''
              this.form.ai_api_key = ''
              this.$success('已清除 API Key')
            }, () => {
              this.clearing = false
            })
          }
        })
      }
    }
  }
</script>

<style scoped lang="less">
  .ai-setting {
    padding: 10px 0;
  }
  .section-title {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 14px;
  }
  .ai-hint {
    color: #80848f;
    font-size: 12px;
    line-height: 1.7;
    margin-top: 4px;
  }
  .ai-tips {
    color: #80848f;
    font-size: 12px;
    line-height: 1.8;
    margin-top: 14px;
  }
</style>
