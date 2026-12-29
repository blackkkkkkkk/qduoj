<template>
  <span v-if="title" class="user-title-badge" :title="title.name" :style="badgeStyle">
    <img class="user-title-icon" :src="title.icon" alt="">
    <span class="user-title-text">{{ title.name }}</span>
  </span>
</template>

<script>
  export default {
    name: 'UserTitle',
    props: {
      username: {
        type: String,
        default: ''
      }
    },
    computed: {
      titleMap () {
        return this.$store.state.userTitleMap || {}
      },
      title () {
        if (!this.username) return null
        return this.titleMap[this.username] || null
      },
      badgeStyle () {
        const raw = (this.title && this.title.bg_color) || '#101c2e'
        const match = /^#([0-9a-f]{6})$/i.exec(raw)
        if (!match) {
          return {backgroundColor: '#101c2e', color: '#dff6ff', borderColor: 'rgba(75, 227, 255, 0.5)'}
        }
        const hex = match[1]
        const r = parseInt(hex.slice(0, 2), 16)
        const g = parseInt(hex.slice(2, 4), 16)
        const b = parseInt(hex.slice(4, 6), 16)
        const luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        const light = luminance > 0.6
        return {
          backgroundColor: '#' + hex,
          color: light ? '#1f2329' : '#f4fbff',
          borderColor: light ? 'rgba(0, 0, 0, 0.18)' : 'rgba(255, 255, 255, 0.3)',
          boxShadow: '0 0 6px rgba(' + r + ', ' + g + ', ' + b + ', 0.35)'
        }
      }
    }
  }
</script>

<style scoped lang="less">
  .user-title-badge {
    display: inline-flex;
    align-items: center;
    vertical-align: middle;
    height: 20px;
    line-height: 20px;
    padding: 0 6px 0 2px;
    margin-left: 5px;
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.3);
    font-size: 12px;
    font-weight: 500;
    white-space: nowrap;
    box-sizing: border-box;
    .user-title-icon {
      width: 16px;
      height: 18px;
      object-fit: contain;
      margin-right: 2px;
      flex: none;
    }
    .user-title-text {
      overflow: hidden;
      text-overflow: ellipsis;
    }
  }
</style>
