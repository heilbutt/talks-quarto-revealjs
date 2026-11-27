-- Typesets formulas with the bundled MathJax (assets/mathjax), so decks need no network
-- connection. A talk that sets `html-math-method` (the format leaves it at `plain`) gets
-- Quarto's rendering of that method instead.
--
-- Runs after Quarto's own filters (see `at: post-quarto` in _extension.yml), so equation
-- numbers and cross-references are already resolved.

local MATHJAX = '../../assets/mathjax'

local enabled = true
local has_math = false

local function Config(meta)
    if PANDOC_WRITER_OPTIONS.html_math_method ~= 'plain' then enabled = false end
    if not enabled or meta.title == nil or meta.pagetitle ~= nil then return nil end
    -- the browser tab title is plain text, keep formulas of the title readable there
    meta.pagetitle = pandoc.utils.stringify(meta.title)
    return meta
end

-- Formulas are passed on as TeX for MathJax. Done here rather than by pandoc, whose
-- MathJax mode makes reveal.js load MathJax 2 from a CDN.
local function Math(math)
    if not enabled then return nil end
    has_math = true
    local tex = math.text:gsub('&', '&amp;'):gsub('<', '&lt;'):gsub('>', '&gt;')
    if math.mathtype == 'DisplayMath' then
        return pandoc.RawInline('html', '<span class="math display">\\[' .. tex .. '\\]</span>')
    end
    return pandoc.RawInline('html', '<span class="math inline">\\(' .. tex .. '\\)</span>')
end

local function Dependencies(doc)
    if not has_math then return nil end
    quarto.doc.add_html_dependency({
        name = 'talk-mathjax',
        version = '3.2.2',
        scripts = {
            { name = 'mathjax-config.js', path = 'mathjax-config.js', afterBody = true },
            { name = 'tex-svg-full.js', path = MATHJAX .. '/tex-svg-full.js', afterBody = true },
        },
    })
    return doc
end

return { { Meta = Config }, { Math = Math }, { Pandoc = Dependencies } }
