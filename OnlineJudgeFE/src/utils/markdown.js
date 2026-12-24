function escapeHtml (text) {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

/**
 * 简易 Markdown 渲染（标题、粗体、斜体、行内代码、代码块、链接、列表、段落）。
 * 先转义 HTML，保证题解内容不会注入脚本。
 */

function renderTableBlock (block) {
  const lines = block.trim().split('\n')
  const parseRow = (line) => line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim())
  const head = parseRow(lines[0])
  const rows = lines.slice(2).map(parseRow)
  let html = '<table class="md-table"><thead><tr>'
  head.forEach(h => { html += '<th>' + h + '</th>' })
  html += '</tr></thead><tbody>'
  rows.forEach(row => {
    html += '<tr>'
    row.forEach(c => { html += '<td>' + c + '</td>' })
    html += '</tr>'
  })
  html += '</tbody></table>'
  return html
}

export function renderMarkdown (text) {
  if (!text) return ''
  // 已是 HTML 的内容直接渲染，避免被转义成源码
  if (/^\s*<(p|div|h[1-6]|ul|ol|li|pre|blockquote|table|strong|em|code|br|span)\b/i.test(text)) {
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
  const codeBlocks = []
  text = text.replace(/```[a-zA-Z0-9+#]*\n?([\s\S]*?)```/g, (match, code) => {
    codeBlocks.push(code.replace(/^\n+|\n+$/g, ''))
    return '\u0000CODE' + (codeBlocks.length - 1) + '\u0000'
  })
  const rawImages = []
  text = text.replace(/<img\b[^>]*>/gi, (match) => {
    rawImages.push(match)
    return '\u0000IMG' + (rawImages.length - 1) + '\u0000'
  })
  let html = escapeHtml(text)

  html = html
    .replace(/^###### (.*)$/gm, '<h6>$1</h6>')
    .replace(/^##### (.*)$/gm, '<h5>$1</h5>')
    .replace(/^#### (.*)$/gm, '<h4>$1</h4>')
    .replace(/^### (.*)$/gm, '<h3>$1</h3>')
    .replace(/^## (.*)$/gm, '<h2>$1</h2>')
    .replace(/^# (.*)$/gm, '<h1>$1</h1>')

  html = html
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\*([^*]+)\*/g, '<em>$1</em>')
    .replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g,
      '<img src="$2" alt="$1" style="max-width:100%;height:auto">')
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener">$1</a>')

  html = html.replace(/^(?:-|\*) (.*)$/gm, '<li>$1</li>')
  html = html.replace(/(?:<li>[\s\S]*?<\/li>\n?)+/g, (list) => '<ul>' + list + '</ul>')

  html = html.split(/\n{2,}/).map((block) => {
    const trimmed = block.trim()
    if (!trimmed) return ''
    if (/^<(h\d|ul|ol|pre|blockquote|li|table)/.test(trimmed)) return trimmed
    // Markdown 表格：首行 | ... |，第二行是 |---|---| 分隔行
    if (/^\|/.test(trimmed)) {
      const tLines = trimmed.split('\n')
      if (tLines.length >= 2 && /^\s*\|[\s\-:|]+\|\s*$/.test(tLines[1])) {
        return renderTableBlock(trimmed)
      }
    }
    // 保留行首空格（代码缩进），HTML 默认会折叠普通空格
    const withSpaces = trimmed.replace(/^ +/gm, match => '&nbsp;'.repeat(match.length))
    return '<p>' + withSpaces.replace(/\n/g, '<br>') + '</p>'
  }).join('')

  html = html.replace(/\u0000CODE(\d+)\u0000/g, (match, index) => {
    // 代码块内容来自原文，必须转义 HTML 特殊字符（如 C++ 的 < >），否则会被浏览器当作标签吞掉
    return '<pre class="md-code"><code>' + escapeHtml(codeBlocks[index]) + '</code></pre>'
  })
  html = html.replace(/\u0000IMG(\d+)\u0000/g, (match, index) => {
    let tag = rawImages[Number(index)] || ''
    if (!/\bstyle\s*=/i.test(tag)) {
      tag = tag.replace(/<img/i, '<img style="max-width:100%;height:auto"')
    }
    return tag
  })
  return html
}
