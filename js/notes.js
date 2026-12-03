/**
 * SEM 5 · ISE Notes - Interactive Study Notes Shared Client Script
 * Lightweight vanilla JavaScript (Zero dependencies)
 * Handles: Theme sync, reading progress, active TOC scrollspy,
 *          progress tracking, code copy, print expansion, KaTeX render,
 *          and mobile TOC sheet with focus trap / Esc dismissal.
 */

(function () {
  'use strict';

  const STORAGE_KEYS = {
    THEME: 'sem5_theme_v1',
    PROGRESS: 'sem5_progress_v1'
  };

  const ICONS = {
    sun: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>`,
    moon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>`
  };

  // --- Initialize on DOMContentLoaded ---
  document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initReadingProgress();
    initTOC();
    initMobileTOCSheet();
    initProgressTracking();
    initSyntaxHighlighting();
    initCopyButtons();
    initPrintButton();
    initMathRendering();
    initQACards();
    initTables();
    initHandwrittenLink();
  });

  // --- 1. Theme Management ---
  function initTheme() {
    const html = document.documentElement;
    const themeBtn = document.getElementById('theme-toggle-btn');
    const themeIcon = document.getElementById('theme-icon');

    function applyTheme(theme) {
      html.setAttribute('data-theme', theme);
      localStorage.setItem(STORAGE_KEYS.THEME, theme);
      if (themeIcon) {
        themeIcon.innerHTML = theme === 'dark' ? ICONS.sun : ICONS.moon;
      }
      if (themeBtn) {
        themeBtn.setAttribute('aria-label', `Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`);
      }
    }

    const currentTheme = html.getAttribute('data-theme') ||
      localStorage.getItem(STORAGE_KEYS.THEME) ||
      (window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
    applyTheme(currentTheme);

    if (themeBtn) {
      themeBtn.addEventListener('click', () => {
        const active = html.getAttribute('data-theme') || 'light';
        const next = active === 'dark' ? 'light' : 'dark';
        applyTheme(next);
      });
    }

    window.addEventListener('storage', (e) => {
      if (e.key === STORAGE_KEYS.THEME && e.newValue) {
        applyTheme(e.newValue);
      }
      if (e.key === STORAGE_KEYS.PROGRESS) {
        updateProgressButtonState();
      }
    });
  }

  // --- 2. Reading Progress Bar ---
  function initReadingProgress() {
    const bar = document.getElementById('reading-progress-bar');
    if (!bar) return;

    window.addEventListener('scroll', () => {
      const scrollTop = window.scrollY || document.documentElement.scrollTop;
      const docHeight = document.documentElement.scrollHeight - document.documentElement.clientHeight;
      if (docHeight > 0) {
        const pct = Math.min(100, Math.max(0, (scrollTop / docHeight) * 100));
        bar.style.width = pct + '%';
      }
    }, { passive: true });
  }

  // --- 3. Active TOC Scrollspy ---
  function initTOC() {
    const links = Array.from(document.querySelectorAll('.toc-nav a'));
    const sections = Array.from(document.querySelectorAll('section[id], header[id], div[id].revision-sheet, div[id].interactive-card, div[id].diagram-card'));
    if (!links.length || !sections.length) return;

    function setActiveLink(activeHref) {
      if (!activeHref) return;
      links.forEach(link => {
        const href = link.getAttribute('href') || '';
        const isMatch = href === activeHref;
        const parentItem = link.closest('.toc-item') || link.parentElement;
        
        if (isMatch) {
          link.classList.add('active');
          if (parentItem && parentItem.classList.contains('toc-item')) {
            parentItem.classList.add('active');
          }
        } else {
          link.classList.remove('active');
          if (parentItem && parentItem.classList.contains('toc-item')) {
            parentItem.classList.remove('active');
          }
        }
      });
    }

    let isClicking = false;
    let clickTimer = null;

    // Immediate click response for smooth TOC navigation
    links.forEach(link => {
      link.addEventListener('click', () => {
        const href = link.getAttribute('href');
        if (href) {
          setActiveLink(href);
          isClicking = true;
          clearTimeout(clickTimer);
          clickTimer = setTimeout(() => {
            isClicking = false;
          }, 1000);
        }
      });
    });

    // Initial highlight if landing with a hash anchor
    if (window.location.hash) {
      setActiveLink(window.location.hash);
    }

    const observer = new IntersectionObserver((entries) => {
      if (isClicking) return;
      const intersecting = entries.filter(e => e.isIntersecting);
      if (intersecting.length > 0) {
        intersecting.sort((a, b) => Math.abs(a.boundingClientRect.top - 92) - Math.abs(b.boundingClientRect.top - 92));
        setActiveLink(`#${intersecting[0].target.id}`);
      }
    }, {
      rootMargin: '-80px 0px -70% 0px',
      threshold: 0
    });

    sections.forEach(s => observer.observe(s));
  }

  // --- 4. Mobile TOC Sheet & Drawer ---
  function initMobileTOCSheet() {
    const mobileBtn = document.getElementById('mobile-toc-btn');
    const closeBtn = document.getElementById('close-toc-btn');
    const sidebar = document.getElementById('notes-sidebar');
    const backdrop = document.getElementById('sidebar-backdrop');
    const mql = window.matchMedia('(min-width: 1024px)');

    function openSheet() {
      if (!sidebar) return;
      sidebar.classList.add('mobile-open');
      if (backdrop) backdrop.classList.add('active');
      if (mobileBtn) mobileBtn.setAttribute('aria-expanded', 'true');
      document.body.style.overflow = 'hidden';
      if (closeBtn) closeBtn.focus();
    }

    function closeSheet() {
      if (!sidebar) return;
      sidebar.classList.remove('mobile-open');
      if (backdrop) backdrop.classList.remove('active');
      if (mobileBtn) {
        mobileBtn.setAttribute('aria-expanded', 'false');
        mobileBtn.focus();
      }
      document.body.style.overflow = '';
    }

    if (mobileBtn) {
      mobileBtn.addEventListener('click', () => {
        const isOpen = sidebar && sidebar.classList.contains('mobile-open');
        if (isOpen) closeSheet();
        else openSheet();
      });
    }

    if (closeBtn) {
      closeBtn.addEventListener('click', closeSheet);
    }

    if (backdrop) {
      backdrop.addEventListener('click', closeSheet);
    }

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && sidebar && sidebar.classList.contains('mobile-open')) {
        closeSheet();
      }
    });

    // Close when clicking a TOC link on mobile
    if (sidebar) {
      sidebar.querySelectorAll('a').forEach(a => {
        a.addEventListener('click', () => {
          if (!mql.matches) {
            closeSheet();
          }
        });
      });
    }

    // Media query listener to reset state on window resize
    function handleBreakpoint(e) {
      if (e.matches) {
        // Desktop breakpoint: close mobile drawer and restore scroll
        if (sidebar) sidebar.classList.remove('mobile-open');
        if (backdrop) backdrop.classList.remove('active');
        if (mobileBtn) mobileBtn.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      }
    }

    if (mql.addEventListener) {
      mql.addEventListener('change', handleBreakpoint);
    } else if (mql.addListener) {
      mql.addListener(handleBreakpoint);
    }
  }

  // --- 5. Progress Tracking ---
  function getProgress() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEYS.PROGRESS) || '{}');
    } catch {
      return {};
    }
  }

  function updateProgressButtonState() {
    const btn = document.getElementById('mark-done-btn');
    if (!btn) return;
    const fileId = btn.getAttribute('data-file-id');
    if (!fileId) return;

    const progress = getProgress();
    const isDone = !!progress[fileId];

    if (isDone) {
      btn.classList.add('active-done');
      btn.querySelector('span').textContent = 'COMPLETED';
    } else {
      btn.classList.remove('active-done');
      btn.querySelector('span').textContent = 'MARK AS DONE';
    }
  }

  function initProgressTracking() {
    const btn = document.getElementById('mark-done-btn');
    if (!btn) return;

    updateProgressButtonState();

    btn.addEventListener('click', () => {
      const fileId = btn.getAttribute('data-file-id');
      if (!fileId) return;

      const progress = getProgress();
      if (progress[fileId]) {
        delete progress[fileId];
      } else {
        progress[fileId] = true;
      }
      localStorage.setItem(STORAGE_KEYS.PROGRESS, JSON.stringify(progress));
      updateProgressButtonState();
    });
  }

  // --- 6. VS Code Dark+ Syntax Highlighter & Copy Buttons ---
  function initSyntaxHighlighting() {
    const CTRL_SET = new Set([
      'if', 'else', 'elif', 'for', 'while', 'do', 'switch', 'case', 'default',
      'break', 'continue', 'return', 'import', 'from', 'as', 'package',
      'try', 'catch', 'except', 'finally', 'throw', 'throws', 'raise',
      'with', 'yield', 'next', 'exit', 'pass', 'continue', 'foreach'
    ]);

    const BASE_KW = new Set([
      'int', 'void', 'char', 'short', 'long', 'float', 'double', 'unsigned',
      'signed', 'const', 'static', 'struct', 'typedef', 'sizeof', 'enum',
      'union', 'extern', 'volatile', 'register', 'inline', 'restrict',
      'public', 'private', 'protected', 'class', 'interface', 'extends',
      'implements', 'abstract', 'final', 'new', 'this', 'super', 'instanceof',
      'synchronized', 'boolean', 'byte', 'true', 'false', 'null', 'bool',
      'auto', 'using', 'namespace', 'virtual', 'override', 'template',
      'typename', 'constexpr', 'nullptr', 'operator', 'friend', 'explicit',
      'def', 'lambda', 'del', 'global', 'nonlocal', 'in', 'is', 'not', 'and',
      'or', 'None', 'True', 'False', 'self', 'cls', 'async', 'await',
      'proc', 'set', 'expr', 'upvar', 'array', 'append', 'lappend', 'eval',
      'BEGIN', 'END', 'function', 'var', 'let', 'export', 'typeof', 'undefined'
    ]);

    const TYPE_NAMES = new Set([
      'uint8_t', 'uint16_t', 'uint32_t', 'uint64_t', 'int8_t', 'int16_t',
      'int32_t', 'int64_t', 'size_t', 'ssize_t', 'socklen_t', 'ptrdiff_t',
      'FILE', 'DIR', 'std', 'string', 'wstring', 'vector', 'map', 'set',
      'unordered_map', 'pair', 'queue', 'stack', 'ifstream', 'ofstream',
      'fstream', 'stringstream', 'cout', 'cin', 'cerr', 'endl', 'hex', 'dec',
      'setw', 'setfill', 'uppercase', 'list', 'dict', 'tuple', 'str', 'bytes',
      'bytearray', 'range', 'enumerate', 'zip', 'len', 'int', 'float', 'bool',
      'np', 'pd', 'plt', 'sns', 'tf', 'torch', 'sklearn', 'ns', 'val'
    ]);

    const TCL_FNS = new Set([
      'puts', 'open', 'close', 'flush', 'gets', 'exec', 'source', 'node',
      'simplex-link', 'duplex-link', 'queue-limit', 'attach-agent', 'connect',
      'at', 'run', 'finish', 'namtrace-all', 'trace-all', 'use-scheduler',
      'ns-random', 'drop-tail', 'DropTail'
    ]);

    function escHtml(str) {
      return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
    }

    function renderString(rawStr) {
      let out = '';
      const escOrFmt = /\\(?:x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|[0-7]{1,3}|.)|%[-+#0 ]*(?:\d+|\*)?(?:\.\d+)?(?:hh|h|l|ll|z)?[diuoxXfFeEgGaAcspn%]/g;
      let last = 0;
      let m;
      while ((m = escOrFmt.exec(rawStr)) !== null) {
        if (m.index > last) {
          out += '<span class="vsc-str">' + escHtml(rawStr.slice(last, m.index)) + '</span>';
        }
        out += '<span class="vsc-esc">' + escHtml(m[0]) + '</span>';
        last = escOrFmt.lastIndex;
      }
      if (last < rawStr.length) {
        out += '<span class="vsc-str">' + escHtml(rawStr.slice(last)) + '</span>';
      }
      return out;
    }

    function emitMultiLineSpan(cls, rawText) {
      const parts = rawText.split('\n');
      return parts.map(part => '<span class="' + cls + '">' + escHtml(part) + '</span>').join('\n');
    }

    function detectLanguage(codeEl) {
      const m = (codeEl.className || '').match(/language-([a-z0-9_+-]+)/i);
      if (m) return m[1].toLowerCase();
      const wrap = codeEl.closest('.code-block-wrap');
      const hdr = wrap ? wrap.querySelector('.code-header span') : null;
      const label = hdr ? hdr.textContent.toLowerCase() : '';
      if (label.includes('terminal') || label.includes('output')) return 'terminal';
      if (label.includes('python')) return 'python';
      if (label.includes('c++')) return 'cpp';
      if (label.includes('java')) return 'java';
      if (label.includes('tcl')) return 'tcl';
      if (label.includes('awk')) return 'awk';
      if (/\b(?:import|export|function|const|let)\b/.test(codeEl.textContent) && /React|document\.|useState/.test(codeEl.textContent)) {
        return 'jsx';
      }
      if (/^\s*#include\b/m.test(codeEl.textContent)) return 'c';
      return 'plain';
    }

    function highlightTerminal(raw) {
      const tokenRe = /(\[[^\]]+\]|"(?:\\.|[^"\\])*"|\b(?:ACCEPTED(?:\s*\([^)]+\))?|ERROR\s+DETECTED!?|REJECTED|PASSED|PASS)\b|\b0[xX][0-9a-fA-F]+\b|\b\d+(?:\.\d+)?%?\b)/g;
      let out = '';
      let last = 0;
      let m;
      while ((m = tokenRe.exec(raw)) !== null) {
        if (m.index > last) out += escHtml(raw.slice(last, m.index));
        const tok = m[0];
        if (tok.startsWith('[')) {
          const isErr = /err|corrupt|drop|reject/i.test(tok);
          out += '<span class="' + (isErr ? 'vsc-err' : 'vsc-tag') + '">' + escHtml(tok) + '</span>';
        } else if (tok.startsWith('"')) {
          out += '<span class="vsc-str">' + escHtml(tok) + '</span>';
        } else if (/ACCEPTED|PASS/i.test(tok)) {
          out += '<span class="vsc-ok">' + escHtml(tok) + '</span>';
        } else if (/ERROR|REJECTED/i.test(tok)) {
          out += '<span class="vsc-err">' + escHtml(tok) + '</span>';
        } else {
          out += '<span class="vsc-num">' + escHtml(tok) + '</span>';
        }
        last = tokenRe.lastIndex;
      }
      if (last < raw.length) out += escHtml(raw.slice(last));
      return out;
    }

    function highlightSource(raw, lang) {
      const len = raw.length;
      let pos = 0;
      let out = '';
      const isCStyle = lang === 'c' || lang === 'cpp' || lang === 'java' || lang === 'js' || lang === 'jsx';
      const isHashCmt = lang === 'python' || lang === 'tcl' || lang === 'awk' || lang === 'bash';

      while (pos < len) {
        const ch = raw[pos];

        // 1. C / C++ preprocessor directives at line start
        if ((lang === 'c' || lang === 'cpp') && ch === '#' && (pos === 0 || raw[pos - 1] === '\n' || /^[ \t]+$/.test(raw.slice(raw.lastIndexOf('\n', pos - 1) + 1, pos)))) {
          const preRe = /#\s*(?:include|define|ifdef|ifndef|elif|else|endif|pragma|undef)\b/y;
          preRe.lastIndex = pos;
          const pm = preRe.exec(raw);
          if (pm) {
            out += '<span class="vsc-ctrl">' + escHtml(pm[0]) + '</span>';
            pos = preRe.lastIndex;
            if (/include\b/.test(pm[0])) {
              const incRe = /([ \t]+)(<[^>\n]+>|"[^"\n]+")/y;
              incRe.lastIndex = pos;
              const im = incRe.exec(raw);
              if (im) {
                out += escHtml(im[1]) + '<span class="vsc-str">' + escHtml(im[2]) + '</span>';
                pos = incRe.lastIndex;
              }
            }
            continue;
          }
        }

        // 2. Block comments /* ... */
        if ((isCStyle || lang === 'awk') && ch === '/' && raw[pos + 1] === '*') {
          const endIdx = raw.indexOf('*/', pos + 2);
          const stop = endIdx === -1 ? len : endIdx + 2;
          out += emitMultiLineSpan('vsc-cmt', raw.slice(pos, stop));
          pos = stop;
          continue;
        }

        // 3. Line comments // ...
        if (isCStyle && ch === '/' && raw[pos + 1] === '/') {
          const nl = raw.indexOf('\n', pos);
          const stop = nl === -1 ? len : nl;
          out += '<span class="vsc-cmt">' + escHtml(raw.slice(pos, stop)) + '</span>';
          pos = stop;
          continue;
        }

        // 4. Hash comments # ...
        if (isHashCmt && ch === '#') {
          const nl = raw.indexOf('\n', pos);
          const stop = nl === -1 ? len : nl;
          out += '<span class="vsc-cmt">' + escHtml(raw.slice(pos, stop)) + '</span>';
          pos = stop;
          continue;
        }

        // 5. Python triple-quoted strings (with optional prefix r/f/b/u)
        if (lang === 'python') {
          const tqRe = /[rRbBfFuU]{0,2}(?:"""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$))/y;
          tqRe.lastIndex = pos;
          const tm = tqRe.exec(raw);
          if (tm) {
            out += emitMultiLineSpan('vsc-str', tm[0]);
            pos = tqRe.lastIndex;
            continue;
          }
        }

        // 6. Standard quoted strings (with optional Python string prefix)
        if (lang === 'python' && /[rRbBfFuU]/.test(ch) && (raw[pos + 1] === '"' || raw[pos + 1] === "'")) {
          const q = raw[pos + 1];
          const strRe = new RegExp(`[rRbBfFuU]{1,2}${q}(?:\\\\.|[^${q}\\\\])*${q}?`, 'y');
          strRe.lastIndex = pos;
          const sm = strRe.exec(raw);
          if (sm) {
            out += '<span class="vsc-kw">' + escHtml(sm[0][0]) + '</span>' + renderString(sm[0].slice(1));
            pos = strRe.lastIndex;
            continue;
          }
        }

        if (ch === '"' || ch === "'" || ((lang === 'js' || lang === 'jsx' || lang === 'bash') && ch === '`')) {
          const q = ch;
          const strRe = q === '`'
            ? /`(?:\\[\s\S]|[^`\\])*`?/y
            : (q === '"' ? /"(?:\\.|[^"\\\n])*"?/y : /'(?:\\.|[^'\\\n])*'?/y);
          strRe.lastIndex = pos;
          const sm = strRe.exec(raw);
          if (sm) {
            out += q === '`' ? emitMultiLineSpan('vsc-str', sm[0]) : renderString(sm[0]);
            pos = strRe.lastIndex;
            continue;
          }
        }

        // 7. Tcl / AWK / Bash $variables
        if ((lang === 'tcl' || lang === 'awk' || lang === 'bash') && ch === '$') {
          const varRe = /\$(?:[A-Za-z_][A-Za-z0-9_]*|\{[^}]+\}|[0-9]+)/y;
          varRe.lastIndex = pos;
          const vm = varRe.exec(raw);
          if (vm) {
            out += '<span class="vsc-var">' + escHtml(vm[0]) + '</span>';
            pos = varRe.lastIndex;
            continue;
          }
        }

        // 8. Tcl CLI flags like -agentName, -color
        if (lang === 'tcl' && ch === '-' && pos > 0 && /\s/.test(raw[pos - 1]) && /[A-Za-z]/.test(raw[pos + 1] || '')) {
          const flagRe = /-[A-Za-z][A-Za-z0-9-]*/y;
          flagRe.lastIndex = pos;
          const fm = flagRe.exec(raw);
          if (fm) {
            out += '<span class="vsc-var">' + escHtml(fm[0]) + '</span>';
            pos = flagRe.lastIndex;
            continue;
          }
        }

        // 9. Numeric literals (hex, floats, NS-2 units like 10Mb, 2ms)
        if (/[0-9]/.test(ch) && (pos === 0 || !/[A-Za-z0-9_]/.test(raw[pos - 1]))) {
          const numRe = /(?:0[xXbBoO][0-9a-fA-F_]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?(?:Mb|kb|ms|us|ns|s|f|L|u|UL|ULL)?)/y;
          numRe.lastIndex = pos;
          const nm = numRe.exec(raw);
          if (nm) {
            out += '<span class="vsc-num">' + escHtml(nm[0]) + '</span>';
            pos = numRe.lastIndex;
            continue;
          }
        }

        // 10. Identifiers, keywords, types, functions, constants
        if (/[A-Za-z_]/.test(ch)) {
          const idRe = lang === 'tcl' ? /[A-Za-z_][A-Za-z0-9_-]*/y : /[A-Za-z_][A-Za-z0-9_]*/y;
          idRe.lastIndex = pos;
          const im = idRe.exec(raw);
          if (im) {
            const word = im[0];
            pos = idRe.lastIndex;
            // Look ahead for optional whitespace then '(' for function calls
            let k = pos;
            while (k < len && (raw[k] === ' ' || raw[k] === '\t')) k++;
            const isCall = raw[k] === '(';

            let cls = '';
            if (CTRL_SET.has(word)) {
              cls = 'vsc-ctrl';
            } else if (BASE_KW.has(word)) {
              cls = 'vsc-kw';
            } else if (TYPE_NAMES.has(word) && !isCall) {
              cls = 'vsc-type';
            } else if (lang === 'tcl' && TCL_FNS.has(word)) {
              cls = 'vsc-fn';
            } else if (isCall) {
              cls = 'vsc-fn';
            } else if (/^[A-Z][A-Z0-9_]{1,}$/.test(word)) {
              cls = 'vsc-kw';
            } else if (/^[A-Z][A-Za-z0-9_]*$/.test(word)) {
              cls = 'vsc-type';
            } else {
              cls = 'vsc-var';
            }

            out += '<span class="' + cls + '">' + escHtml(word) + '</span>';
            continue;
          }
        }

        // 11. Decorators (@annotation / @decorator)
        if ((lang === 'python' || lang === 'java') && ch === '@') {
          const decRe = /@[A-Za-z_][A-Za-z0-9_.]*/y;
          decRe.lastIndex = pos;
          const dm = decRe.exec(raw);
          if (dm) {
            out += '<span class="vsc-type">' + escHtml(dm[0]) + '</span>';
            pos = decRe.lastIndex;
            continue;
          }
        }

        // 12. Fallback punctuation / whitespace
        out += escHtml(ch);
        pos++;
      }

      return out;
    }

    const isReactNotes = /\/notes\/reactjs\//i.test(window.location.href);

    document.querySelectorAll('pre code').forEach(codeEl => {
      const pre = codeEl.closest('pre');
      const wrap = codeEl.closest('.code-block-wrap');
      const hasLangClass = /\blanguage-/.test(codeEl.className || '');
      const raw = codeEl.textContent || '';
      const isReactCode = isReactNotes && raw.includes('\n');
      if (!wrap && !hasLangClass && !isReactCode) return;

      if (!raw.trim()) return;
      codeEl.dataset.rawCode = raw;

      const lang = hasLangClass || wrap ? detectLanguage(codeEl) : 'jsx';
      let highlighted;
      if (lang === 'terminal') {
        highlighted = highlightTerminal(raw);
      } else if (lang !== 'plain') {
        highlighted = highlightSource(raw, lang);
      } else {
        highlighted = highlightTerminal(raw);
      }

      if (pre) pre.classList.add('vsc-editor');

      const lines = highlighted.split('\n');
      if (lang !== 'terminal' && lang !== 'plain' && lines.length >= 2 && pre) {
        pre.classList.add('vsc-pre-numbered');
        codeEl.innerHTML = lines.map(line => '<span class="vsc-line">' + (line || ' ') + '</span>').join('');
      } else {
        codeEl.innerHTML = highlighted;
      }
    });
  }

  function initCopyButtons() {
    document.querySelectorAll('.copy-code-btn').forEach(btn => {
      if (btn.hasAttribute('onclick')) return;
      btn.addEventListener('click', async () => {
        const wrap = btn.closest('.code-block-wrap');
        const codeEl = wrap ? wrap.querySelector('code, pre') : null;
        if (!codeEl) return;

        const text = codeEl.dataset.rawCode != null ? codeEl.dataset.rawCode : codeEl.innerText;
        try {
          await navigator.clipboard.writeText(text);
          const origText = btn.textContent;
          btn.textContent = 'COPIED!';
          btn.style.color = '#4EC9B0';
          btn.style.borderColor = '#4EC9B0';
          setTimeout(() => {
            btn.textContent = origText;
            btn.style.color = '';
            btn.style.borderColor = '';
          }, 1800);
        } catch (err) {
          console.warn('Clipboard copy failed:', err);
        }
      });
    });
  }

  // --- 7. Print Button ---
  function initPrintButton() {
    const printBtn = document.getElementById('print-btn');
    if (printBtn) {
      printBtn.addEventListener('click', () => {
        document.querySelectorAll('details.model-answer').forEach(d => d.setAttribute('open', 'true'));
        document.querySelectorAll('.qa-card').forEach(c => {
          c.classList.add('open');
          const btn = c.querySelector('.qa-toggle');
          if (btn) btn.setAttribute('aria-expanded', 'true');
        });
        window.print();
      });
    }
  }

  // --- 8. KaTeX Math Auto-Rendering ---
  function initMathRendering() {
    const mathDelimiters = [
      { left: '$$', right: '$$', display: true },
      { left: '$', right: '$', display: false },
      { left: '\\[', right: '\\]', display: true },
      { left: '\\(', right: '\\)', display: false }
    ];

    function renderMath(root) {
      if (typeof renderMathInElement === 'function') {
        try {
          renderMathInElement(root || document.body, {
            delimiters: mathDelimiters,
            ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code', 'svg', 'option'],
            throwOnError: false
          });
        } catch (err) {
          console.error('KaTeX auto-render execution failed:', err);
        }
      }
    }

    // Attach to details elements so newly opened collapsible sections are rendered
    document.querySelectorAll('details').forEach(d => {
      d.addEventListener('toggle', () => {
        if (d.open) renderMath(d);
      });
    });

    if (typeof renderMathInElement === 'function') {
      renderMath(document.body);
      return;
    }

    // Dynamic loader fallback if KaTeX script tags are absent or deferred
    function getKaTeXBasePath() {
      const katexCss = document.querySelector('link[href*="katex.min.css"]');
      if (katexCss && katexCss.getAttribute('href')) {
        return katexCss.getAttribute('href').replace(/katex\.min\.css.*$/, '');
      }
      const notesScript = document.querySelector('script[src*="notes.js"]');
      if (notesScript && notesScript.getAttribute('src')) {
        return notesScript.getAttribute('src').replace(/js\/notes\.js.*$/, 'assets/katex/');
      }
      return '../../../assets/katex/';
    }

    const basePath = getKaTeXBasePath();
    const katexJsUrl = basePath + 'katex.min.js';
    const autoRenderJsUrl = basePath + 'contrib/auto-render.min.js';

    function loadScript(src, cb) {
      const script = document.createElement('script');
      script.src = src;
      script.async = false;
      script.onload = cb;
      script.onerror = () => {
        console.error(`CRITICAL: Failed to load KaTeX asset: ${src}`);
      };
      document.head.appendChild(script);
    }

    loadScript(katexJsUrl, () => {
      loadScript(autoRenderJsUrl, () => {
        renderMath(document.body);
      });
    });
  }

  // --- 9. QA Card Collapsible Toggles ---
  function initQACards() {
    document.querySelectorAll('.qa-toggle').forEach(btn => {
      btn.addEventListener('click', () => {
        const card = btn.closest('.qa-card');
        if (card) {
          const isOpen = card.classList.toggle('open');
          btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        }
      });
    });
  }

  // --- 10. Table Containers ---
  function initTables() {
    document.querySelectorAll('article table').forEach(tbl => {
      if (!tbl.closest('.table-wrap') && !tbl.closest('.table-responsive')) {
        const wrap = document.createElement('div');
        wrap.className = 'table-wrap';
        tbl.parentNode.insertBefore(wrap, tbl);
        wrap.appendChild(tbl);
      }
    });
  }

  // --- 11. Handwritten Notebook Link ---
  function initHandwrittenLink() {
    const match = window.location.pathname.match(/\/notes\/([a-z0-9_-]+)\/unit(\d+)\//i) ||
                  window.location.href.match(/\/notes\/([a-z0-9_-]+)\/unit(\d+)\//i);
    if (!match) return;
    const subject = match[1].toLowerCase();
    const unit = match[2];
    const pdfName = `${subject}-unit${unit}-handwritten.pdf`;
    const pdfPath = `handwritten/${pdfName}`;

    // 1. Add topbar button if not already present
    const topbarRight = document.querySelector('.topbar-right');
    const printBtn = document.getElementById('print-btn');
    if (topbarRight && !document.getElementById('handwritten-topbar-btn')) {
      const hwBtn = document.createElement('a');
      hwBtn.id = 'handwritten-topbar-btn';
      hwBtn.href = pdfPath;
      hwBtn.download = pdfName;
      hwBtn.className = 'pill-action-btn';
      hwBtn.title = 'Download handwritten notebook PDF (A4 vector ink)';
      hwBtn.innerHTML = `
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M12 19l7-7 3 3-7 7-3-3z"></path>
          <path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"></path>
          <circle cx="11" cy="11" r="2"></circle>
        </svg>
        <span class="btn-label-desktop">HANDWRITTEN PDF</span>
      `;
      if (printBtn) {
        topbarRight.insertBefore(hwBtn, printBtn);
      } else {
        topbarRight.prepend(hwBtn);
      }
    }

    // 2. Add subtle link card right before unit navigation footer
    const footer = document.querySelector('.unit-nav-footer');
    if (footer && !document.getElementById('handwritten-notes-card')) {
      const card = document.createElement('div');
      card.id = 'handwritten-notes-card';
      card.className = 'handwritten-notes-card';
      card.innerHTML = `
        <div class="handwritten-card-inner">
          <div class="handwritten-card-info">
            <span class="handwritten-card-tag">HANDWRITTEN NOTEBOOK</span>
            <h3 class="handwritten-card-title">Handwritten Notebook (PDF)</h3>
            <p class="handwritten-card-desc">Prefer reading with authentic student handwriting and lined paper aesthetics? Open or download the vector notebook PDF with hand-drawn diagrams, KaTeX formulas, and ruled notebook pages.</p>
          </div>
          <div class="handwritten-card-actions">
            <a href="${pdfPath}" target="_blank" rel="noopener" class="pill-action-btn" title="View handwritten notebook PDF in new tab">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="margin-right:4px;">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                <circle cx="12" cy="12" r="3"></circle>
              </svg>
              <span>VIEW PDF</span>
            </a>
            <a href="${pdfPath}" download="${pdfName}" class="pill-action-btn active-done" title="Download handwritten notebook PDF">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="margin-right:4px;">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                <polyline points="7 10 12 15 17 10"></polyline>
                <line x1="12" y1="15" x2="12" y2="3"></line>
              </svg>
              <span>DOWNLOAD</span>
            </a>
          </div>
        </div>
      `;
      footer.parentNode.insertBefore(card, footer);
    }
  }
})();

