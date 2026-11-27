// Configuration of the bundled MathJax (assets/mathjax), loaded right before it.
// math.lua writes formulas as <span class="math ...">\(...\)</span>; only those are typeset.
window.MathJax = {
    tex: {
        inlineMath: [['\\(', '\\)']],
        displayMath: [['\\[', '\\]']],
    },
    // SVG output needs no font files, and with a local cache every formula is self-contained
    svg: { fontCache: 'local' },
    options: {
        enableMenu: false,
        ignoreHtmlClass: 'reveal',
        processHtmlClass: 'math',
    },
    startup: {
        ready() {
            MathJax.startup.defaultReady();
            MathJax.startup.promise.then(() => {
                // formulas change the height of slide content, e.g. next to stretched figures
                if (window.Reveal && Reveal.isReady()) Reveal.layout();
                window.talkMathReady = true;
            });
        },
    },
};
