<template>
  <div class="oj-code-block" :style="styleObject">
    <div class="oj-code-scroll">
      <div class="oj-code-gutter" aria-hidden="true">
        <span v-for="line in lineCount" :key="line">{{ line }}</span>
      </div>
      <pre v-highlight="code"><code :class="language"></code></pre>
    </div>
  </div>
</template>

<script>
  export default {
    name: 'highlight',
    data () {
      return {
        styleObject: {
          'border-left': '2px solid green'
        }
      }
    },
    props: {
      language: {
        type: String
      },
      code: {
        required: true,
        type: String
      },
      borderColor: {
        type: String,
        default: 'green'
      }
    },
    computed: {
      normalizedCode () {
        return String(this.code || '')
          .replace(/\r\n?/g, '\n')
          .replace(/\n$/, '')
      },
      lineCount () {
        return Math.max(1, this.normalizedCode.split('\n').length)
      }
    },
    watch: {
      'borderColor' (newVal, oldVal) {
        this.styleObject['border-left'] = '2.5px solid ' + newVal
      }
    }
  }
</script>
