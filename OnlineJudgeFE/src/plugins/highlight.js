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
import 'highlight.js/styles/atom-one-light.css'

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

function highlightBlocks (el, value) {
  if (!el) return
  const targets = el.tagName === 'CODE' && el.parentNode && el.parentNode.tagName === 'PRE'
    ? [el]
    : Array.from(el.querySelectorAll('pre code'))
  targets.forEach((target) => {
    if (value) target.textContent = value
    hljs.highlightBlock(target)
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
