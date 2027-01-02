import hljs from 'highlight.js/lib/highlight'
import bash from 'highlight.js/lib/languages/bash'
import cpp from 'highlight.js/lib/languages/cpp'
import cs from 'highlight.js/lib/languages/cs'
import css from 'highlight.js/lib/languages/css'
import dockerfile from 'highlight.js/lib/languages/dockerfile'
import go from 'highlight.js/lib/languages/go'
import java from 'highlight.js/lib/languages/java'
import javascript from 'highlight.js/lib/languages/javascript'
import json from 'highlight.js/lib/languages/json'
import kotlin from 'highlight.js/lib/languages/kotlin'
import lua from 'highlight.js/lib/languages/lua'
import makefile from 'highlight.js/lib/languages/makefile'
import markdown from 'highlight.js/lib/languages/markdown'
import matlab from 'highlight.js/lib/languages/matlab'
import objectivec from 'highlight.js/lib/languages/objectivec'
import perl from 'highlight.js/lib/languages/perl'
import php from 'highlight.js/lib/languages/php'
import plaintext from 'highlight.js/lib/languages/plaintext'
import python from 'highlight.js/lib/languages/python'
import r from 'highlight.js/lib/languages/r'
import ruby from 'highlight.js/lib/languages/ruby'
import rust from 'highlight.js/lib/languages/rust'
import scala from 'highlight.js/lib/languages/scala'
import shell from 'highlight.js/lib/languages/shell'
import sql from 'highlight.js/lib/languages/sql'
import swift from 'highlight.js/lib/languages/swift'
import typescript from 'highlight.js/lib/languages/typescript'
import vbnet from 'highlight.js/lib/languages/vbnet'
import xml from 'highlight.js/lib/languages/xml'
import yaml from 'highlight.js/lib/languages/yaml'
import 'highlight.js/styles/atom-one-dark.css'

const languages = {
  bash,
  cpp,
  csharp: cs,
  css,
  dockerfile,
  go,
  java,
  javascript,
  json,
  kotlin,
  lua,
  makefile,
  markdown,
  matlab,
  objectivec,
  perl,
  php,
  plaintext,
  python,
  r,
  ruby,
  rust,
  scala,
  shell,
  sql,
  swift,
  text: plaintext,
  typescript,
  vbnet,
  xml,
  yaml
}

Object.keys(languages).forEach((name) => {
  hljs.registerLanguage(name, languages[name])
})

const COLLAPSE_LINE_LIMIT = 10

function normalizeCodeText (text) {
  return String(text || '')
    .replace(/\r\n?/g, '\n')
    .replace(/\n$/, '')
}

function createCodeGutter (lineCount) {
  const gutter = document.createElement('div')
  gutter.className = 'oj-code-gutter'
  gutter.setAttribute('aria-hidden', 'true')
  for (let line = 1; line <= lineCount; line += 1) {
    const number = document.createElement('span')
    number.textContent = String(line)
    gutter.appendChild(number)
  }
  return gutter
}

function setToggleLabel (button, expanded) {
  button.innerHTML = '<span>' + (expanded ? '收起' : '展开') + '</span>' +
    '<span class="oj-code-chevron' + (expanded ? ' is-up' : '') + '">⌄</span>'
  button.setAttribute('aria-expanded', expanded ? 'true' : 'false')
}

function createCodeToggle (wrapper) {
  const button = document.createElement('button')
  button.type = 'button'
  button.className = 'oj-code-toggle'
  setToggleLabel(button, false)
  button.addEventListener('click', () => {
    const expanded = !wrapper.classList.contains('is-expanded')
    wrapper.classList.toggle('is-expanded', expanded)
    wrapper.classList.toggle('is-collapsed', !expanded)
    setToggleLabel(button, expanded)
  })
  return button
}

function enhanceCodeBlock (pre, code) {
  if (!pre || !code) return
  if (pre.closest && pre.closest('.oj-code-block')) return
  const parent = pre.parentNode
  if (!parent) return
  const lineCount = Math.max(1, normalizeCodeText(code.textContent).split('\n').length)
  const wrapper = document.createElement('div')
  wrapper.className = 'oj-code-block'
  const scroll = document.createElement('div')
  scroll.className = 'oj-code-scroll'
  scroll.appendChild(createCodeGutter(lineCount))
  parent.insertBefore(wrapper, pre)
  scroll.appendChild(pre)
  wrapper.appendChild(scroll)
  if (lineCount > COLLAPSE_LINE_LIMIT) {
    wrapper.classList.add('is-long', 'is-collapsed')
    wrapper.appendChild(createCodeToggle(wrapper))
  }
}

function highlightBlocks (el, value) {
  if (!el) return
  const targets = el.tagName === 'CODE' && el.parentNode && el.parentNode.tagName === 'PRE'
    ? [el]
    : Array.from(el.querySelectorAll('pre code'))
  targets.forEach((target) => {
    if (value) target.textContent = value
    hljs.highlightBlock(target)
    const pre = target.parentNode
    if (pre && pre.tagName === 'PRE') enhanceCodeBlock(pre, target)
  })
}

export default {
  install (Vue) {
    Vue.directive('highlight', {
      deep: true,
      bind (el, binding) {
        highlightBlocks(el, binding.value)
      },
      componentUpdated (el, binding) {
        highlightBlocks(el, binding.value)
      }
    })
  }
}
