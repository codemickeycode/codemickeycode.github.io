(function () {
  const header = '<header class="site-header"><div class="shell nav"><a class="wordmark" href="index.html">code<span>mickey</span>code</a><button class="menu-toggle" type="button" aria-label="Toggle navigation" aria-expanded="false" aria-controls="site-menu">Menu</button><nav class="menu" id="site-menu" aria-label="Main navigation"><a href="work.html">Projects & Talks</a><a href="cv.html">CV</a><a href="https://blog.codemickeycode.com/" target="_blank" rel="noopener">Blog</a></nav></div></header>';
  const footer = `<footer class="site-footer"><div class="shell footer-inner">
    <span>Code. Passion. Freedom. Making a Difference.</span>
    <nav class="footer-social" aria-label="Social media">
      <a href="https://www.linkedin.com/in/codemickeycode" target="_blank" rel="noopener" aria-label="LinkedIn" title="LinkedIn">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true" focusable="false"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.049c.476-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.124 2.062 2.062 0 0 1 0 4.124zM7.119 20.452H3.555V9h3.564zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0z"/></svg>
      </a>
      <a href="https://github.com/codemickeycode" target="_blank" rel="noopener" aria-label="GitHub" title="GitHub">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true" focusable="false"><path d="M12 .297a12 12 0 0 0-3.793 23.385c.6.111.82-.261.82-.577v-2.234c-3.338.726-4.043-1.416-4.043-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.09-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.835 2.807 1.305 3.492.998.108-.776.418-1.305.762-1.605-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.323 3.301 1.23a11.52 11.52 0 0 1 6.006 0c2.291-1.553 3.297-1.23 3.297-1.23.654 1.652.243 2.873.119 3.176.77.84 1.235 1.91 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.216.694.825.576A12.001 12.001 0 0 0 12 .297z"/></svg>
      </a>
      <a href="https://twitter.com/codemickeycode" target="_blank" rel="noopener" aria-label="Twitter / X" title="Twitter / X">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true" focusable="false"><path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.64 7.584H.472l8.6-9.835L0 1.154h7.594l5.243 6.932zM17.61 20.644h2.039L6.486 3.24H4.298z"/></svg>
      </a>
    </nav>
    <span>© <span data-year></span> Micaela Reyes</span>
  </div></footer>`;

  document.querySelectorAll('[data-partial="header"]').forEach(function (placeholder) {
    placeholder.outerHTML = header;
  });

  document.querySelectorAll('[data-partial="footer"]').forEach(function (placeholder) {
    placeholder.outerHTML = footer;
  });
}());
