import marked from 'marked'

function sanitizeRawImg (tag) {
  let safe = tag
    // 过滤事件属性和 javascript: 协议，避免富文本图片带入脚本
    .replace(/\s+on[a-z]+\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi, '')
    .replace(/\s+(src|href)\s*=\s*(["'])\s*javascript:[^"']*\2/gi, '')
  if (!/^<img\b/i.test(safe)) return ''
  if (!/\bstyle\s*=/i.test(safe)) {
    safe = safe.replace(/<img/i, '<img style="max-width:100%;height:auto"')
  }
  return safe
}

function decodeHtmlEntities (text) {
  return String(text || '')
    .replace(/&#x([0-9a-f]+);/gi, (match, hex) => String.fromCodePoint(parseInt(hex, 16)))
    .replace(/&#(\d+);/g, (match, code) => String.fromCodePoint(parseInt(code, 10)))
    .replace(/&nbsp;/g, ' ')
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&apos;/g, "'")
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&')
}

function headingSlug (text) {
  return String(text || '')
    .trim()
    .toLowerCase()
    .replace(/@@OJRAW(?:IMG|INLINE)\d+@@/g, '')
    .replace(/[^\w\u3400-\u9fff\s-]/g, '')
    .trim()
    .replace(/\s+/g, '-')
    .replace(/-+/g, '-')
    .replace(/^-+|-+$/g, '')
}

function addHeadingIds (html) {
  const used = Object.create(null)
  return html.replace(/<h([1-6])\b[^>]*>([\s\S]*?)<\/h\1>/gi, (match, level, inner) => {
    const plain = decodeHtmlEntities(
      String(inner || '').replace(/<[^>]*>/g, '').replace(/@@OJRAW(?:IMG|INLINE)\d+@@/g, '')
    )
    const base = headingSlug(plain) || 'section'
    let id = base
    let suffix = 1
    while (used[id]) {
      id = base + '-' + suffix
      suffix += 1
    }
    used[id] = true
    return '<h' + level + ' id="' + id + '">' + inner + '</h' + level + '>'
  })
}

/**
 * Markdown 渲染：
 * - 使用成熟的 marked 解析器（表格、引用块、围栏代码块、标题、列表、分割线等）
 * - 统一换行符（兼容 Windows 导入的 CRLF 文档）
 * - 对 Markdown 中的原始 HTML 做转义/清理，防止 XSS
 * - 已是富文本 HTML 的内容原样渲染，兼容旧文章/题面内容
 */
export function renderMarkdown (text) {
  if (!text) return ''
  text = String(text)
    .replace(/^\uFEFF/, '')
    .replace(/\r\n?/g, '\n')

  // 已是 HTML 的内容直接渲染，避免被转义成源码
  if (/^\s*<(p|div|h[1-6]|ul|ol|li|pre|blockquote|table|strong|em|code|br|span|img|a|font|hr)\b/i.test(text)) {
    return text
  }

  // Markdown 内容可能来自富文本字段，先解码 HTML 实体（如 &#039;、&lt;），避免显示为乱码
  text = text
    .replace(/&#(\d+);/g, (m, code) => String.fromCharCode(parseInt(code, 10)))
    .replace(/&#x([0-9a-fA-F]+);/g, (m, hex) => String.fromCharCode(parseInt(hex, 16)))
    .replace(/&quot;/g, '"')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&')

  // 保留 Markdown 中安全的原始 <img> 标签和无属性的下划线/高亮/上下标标签
  // （跳过代码块/行内代码中的内容）
  const rawImages = []
  const rawInlineTags = []
  text = text.replace(/```[\s\S]*?```|`[^`\n]+`|<img\b[^>]*>|<\/?(?:u|mark|sub|sup)\s*>/gi, (match) => {
    if (/^`/.test(match)) return match
    if (/^<img\b/i.test(match)) {
      const safe = sanitizeRawImg(match)
      if (!safe) return ''
      rawImages.push(safe)
      return '@@OJRAWIMG' + (rawImages.length - 1) + '@@'
    }
    const tag = match.match(/^<(\/?)(u|mark|sub|sup)\s*>$/i)
    if (!tag) return ''
    rawInlineTags.push('<' + tag[1] + tag[2].toLowerCase() + '>')
    return '@@OJRAWINLINE' + (rawInlineTags.length - 1) + '@@'
  })

  let html = marked(text, {
    gfm: true,
    tables: true,
    breaks: true,
    sanitize: true,
    smartLists: true,
    smartypants: false
  })

  // 保持与旧样式兼容：代码块/表格加原有 class
  html = html
    .replace(/<pre>/g, '<pre class="md-code">')
    .replace(/<table>/g, '<table class="md-table">')
    .replace(/<table class="md-table">([\s\S]*?)<\/table>/g,
      '<div class="md-table-wrap"><table class="md-table">$1</table></div>')

  // 为标题生成可用的锚点 id（兼容中文目录链接）；旧解析器对中文标题会生成空 id
  html = addHeadingIds(html)

  html = html.replace(/@@OJRAWIMG(\d+)@@/g, (match, index) => rawImages[Number(index)] || '')
  html = html.replace(/@@OJRAWINLINE(\d+)@@/g, (match, index) => rawInlineTags[Number(index)] || '')
  return html
}
