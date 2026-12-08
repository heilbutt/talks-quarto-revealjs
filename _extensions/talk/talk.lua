-- Shared filter of the talk formats.
--
--  * builds the footer bar (logo | author | event | date | slide number) from the
--    document metadata, and the logo in the corner of the slides of a format that has one;
--    talk.js places them on the slides
--  * provides the logo and author fields used by the title slide partial
--  * gives section slides (level-1 headings) the accent colour of the theme as background,
--    unless the format leaves them plain
--  * marks slides with the title of their section (eyebrow) and gathers their sources
--  * ships the Inter font and talk.js with the rendered deck

local stringify = pandoc.utils.stringify

local LOGOS = quarto.utils.resolve_path('../../assets/logos')
local FONTS = '../../assets/fonts/inter'
local MIME = { svg = 'image/svg+xml', png = 'image/png', webp = 'image/webp', jpg = 'image/jpeg', jpeg = 'image/jpeg' }

-- logos are inlined as data URIs, so decks do not depend on files outside the talk directory
local function logo_uri(name)
    name = stringify(name)
    local ext = (name:match('%.(%w+)$') or ''):lower()
    local file = io.open(pandoc.path.join({ LOGOS, name }), 'rb')
    if file == nil or MIME[ext] == nil then
        quarto.log.warning('talk: cannot read logo "' .. name .. '" from ' .. LOGOS)
        return nil
    end
    local bytes = file:read('a')
    file:close()
    return 'data:' .. MIME[ext] .. ';base64,' .. quarto.base64.encode(bytes)
end

-- metadata value -> HTML string
local function html(value)
    if value == nil then return nil end
    local inlines = value
    if pandoc.utils.type(value) ~= 'Inlines' then
        inlines = pandoc.Inlines({ pandoc.Str(stringify(value)) })
    end
    local out = pandoc.write(pandoc.Pandoc({ pandoc.Plain(inlines) }), 'html')
    return (out:gsub('%s+$', ''))
end

local function is_list(value)
    return pandoc.utils.type(value) == 'List' or pandoc.utils.type(value) == 'table' and value[1] ~= nil
end

local function items(value)
    if value == nil then return {} end
    return is_list(value) and value or { value }
end

-- the authors in front-matter order, from Quarto's normalised by-author: name as HTML, the
-- speaker flag (speaker: true, kept by Quarto under metadata) and the affiliation numbers
local function author_list(meta)
    local list = {}
    for _, author in ipairs(meta['by-author'] or {}) do
        if author.name and author.name.literal then
            local numbers = {}
            for _, affiliation in ipairs(author.affiliations or {}) do
                if affiliation.number then numbers[#numbers + 1] = tonumber(stringify(affiliation.number)) end
            end
            table.sort(numbers)
            local speaker = author.metadata and author.metadata.speaker == true
            list[#list + 1] = { name = html(author.name.literal), speaker = speaker, numbers = numbers }
        end
    end
    -- a single author gives the talk
    if #list == 1 then list[1].speaker = true end
    return list
end

-- the institute field as given (not numbered), else the affiliations of the authors in the
-- order of their numbers; numbered only when there are several
local function institute_list(meta)
    local list = {}
    if meta.institute and stringify(meta.institute) ~= '' then
        for _, name in ipairs(items(meta.institute)) do
            if stringify(name) ~= '' then list[#list + 1] = { name = html(name) } end
        end
        return list, false
    end
    for _, affiliation in ipairs(meta['by-affiliation'] or {}) do
        if affiliation.name then
            list[#list + 1] = { name = html(affiliation.name), number = stringify(affiliation.number or '') }
        end
    end
    table.sort(list, function(a, b) return (tonumber(a.number) or 0) < (tonumber(b.number) or 0) end)
    return list, #list > 1
end

local function sup(numbers)
    if #numbers == 0 then return '' end
    return '<sup>' .. table.concat(numbers, ',') .. '</sup>'
end

-- every author (name, superscripts, comma) is a unit that does not break, so lines break
-- only between authors
local function authors_html(list, numbered)
    local out = {}
    for i, author in ipairs(list) do
        out[i] = '<span class="talk-author' .. (author.speaker and ' talk-speaker' or '') .. '">'
            .. '<span class="talk-name">' .. author.name .. '</span>'
            .. (numbered and sup(author.numbers) or '')
            .. (i < #list and ',' or '') .. '</span>'
    end
    return table.concat(out, ' ')
end

local function institutes_html(list, numbered)
    local out = {}
    for i, institute in ipairs(list) do
        out[i] = '<span class="talk-institute">' .. (numbered and sup({ institute.number }) or '')
            .. institute.name .. '</span>'
    end
    return table.concat(out, ' ')
end

-- the footer names the speakers, or all authors if none is marked
local function footer_authors(list)
    local names = {}
    for _, author in ipairs(list) do
        if author.speaker then names[#names + 1] = author.name end
    end
    if #names == 0 then
        for _, author in ipairs(list) do names[#names + 1] = author.name end
    end
    return table.concat(names, ', ')
end

-- a brand logo is a file name or a list of them, shown side by side
local function logos(value)
    local out = {}
    for _, name in ipairs(items(value)) do
        local uri = logo_uri(name)
        if uri then out[#out + 1] = '<img src="' .. uri .. '" alt="">' end
    end
    return table.concat(out)
end

-- an optional part of the footer and the corner logo: nothing without content
local function element(tag, class, content)
    if content == nil or content == '' then return '' end
    return '<' .. tag .. ' class="' .. class .. '">' .. content .. '</' .. tag .. '>'
end

local function footer_item(class, content)
    return element('span', 'talk-footer-item talk-footer-' .. class, content)
end

-- an optional front-matter field as HTML: nil when it is left out or empty
local function optional(value)
    if value == nil or stringify(value) == '' then return nil end
    return html(value)
end

-- title-on-accent of the brand: the title and section slides are on the accent colour unless
-- the format says false
local function on_accent(meta)
    local value = (meta['talk-brand'] or {})['title-on-accent']
    return not (value == false or value ~= nil and stringify(value) == 'false')
end

local function Meta(meta)
    local brand = meta['talk-brand'] or {}

    local authors = author_list(meta)
    local institutes, numbered = institute_list(meta)
    if #authors > 0 then meta['talk-authors'] = pandoc.RawInline('html', authors_html(authors, numbered)) end
    if #institutes > 0 then meta['talk-institutes'] = pandoc.RawInline('html', institutes_html(institutes, numbered)) end
    -- long author lists are set smaller
    if #authors > 16 then
        meta['talk-authors-size'] = 'talk-authors-lots'
    elseif #authors > 8 then
        meta['talk-authors-size'] = 'talk-authors-many'
    end
    meta['talk-title-logo'] = pandoc.RawInline('html', logos(brand['title-logo']))
    if on_accent(meta) then meta['talk-title-on-accent'] = true end
    -- optional fields that are left empty count as left out, for the title slide as well
    for _, key in ipairs({ 'subtitle', 'event' }) do
        if meta[key] ~= nil and stringify(meta[key]) == '' then meta[key] = nil end
    end

    -- what talk.js puts on every slide: the footer bar and, if the format has one, the corner logo
    local furniture = '<template id="talk-furniture"><div class="talk-footer">'
    .. element('span', 'talk-footer-logo', logos(brand['logo']))
    .. element('span', 'talk-footer-logo talk-footer-logo-on-light', logos(brand['logo-on-light']))
    .. footer_item('author', optional(meta['short-author']) or footer_authors(authors))
    .. footer_item('event', optional(meta['short-event']) or optional(meta['event']))
    .. footer_item('date', html(meta['date']))
    .. '<span class="talk-footer-number"></span>'
    .. '</div>'
    .. element('div', 'talk-slide-logo', logos(brand['slide-logo']))
    .. '</template>'
    quarto.doc.include_text('after-body', furniture)
    
    quarto.doc.add_html_dependency({
        name = 'talk-inter',
        version = '4.1',
        stylesheets = { FONTS .. '/inter.css' },
        resources = {
            { name = 'InterVariable.woff2', path = FONTS .. '/InterVariable.woff2' },
            { name = 'InterVariable-Italic.woff2', path = FONTS .. '/InterVariable-Italic.woff2' },
        },
    })
    quarto.doc.add_html_dependency({ name = 'talk', version = '0.1.0', scripts = { 'talk.js' } })
    return meta
end

-- headings up to slide-level (set in _extension.yml, 2 if a format leaves it out) start a slide
local SLIDE_LEVEL = PANDOC_WRITER_OPTIONS.slide_level or 2

local function starts_slide(block)
    return block.t == 'HorizontalRule' or block.t == 'Header' and block.level <= SLIDE_LEVEL
end

-- inlines -> one line of plain text in capitals; maths (as Unicode where possible) and code
-- keep their case, which CSS text-transform would not
local function eyebrow_text(inlines)
    inlines = inlines:walk({
        Note = function() return {} end,
        Str = function(str) return pandoc.Str(pandoc.text.upper(str.text)) end,
    })
    local text = pandoc.write(pandoc.Pandoc({ pandoc.Plain(inlines) }), 'plain', { wrap_text = 'none' })
    return (text:gsub('%s+', ' '):gsub('^ ', ''):gsub(' $', ''))
end

local function has_background(header)
    for name, _ in pairs(header.attributes) do
        if name:match('background') then return true end
    end
    return false
end

-- A level-1 heading is a section slide on the accent colour, unless it sets a background of its
-- own or the format leaves these slides plain (title-on-accent: false). The colour stays a CSS
-- variable, reveal reads the computed colour to mark the slide as dark.
-- Every level-2 slide after it carries the section title in data-talk-eyebrow, which base.scss
-- shows above the headline. Slides before the first section get an empty one, which keeps the
-- line, so headlines stay put; a deck without sections gets none.
-- In a format with a logo in the corner of the slides, the level-2 slides are marked
-- (.talk-beside-logo) for base.scss to keep eyebrow and headline clear of it.
local function sections(doc)
    local has_sections, accent = false, on_accent(doc.meta)
    local beside_logo = (doc.meta['talk-brand'] or {})['slide-logo'] ~= nil
    for _, block in ipairs(doc.blocks) do
        if block.t == 'Header' and block.level == 1 then
            has_sections = true
            if accent and not has_background(block) then block.attributes['background-color'] = 'var(--talk-accent)' end
        elseif block.t == 'Header' and block.level == 2 and beside_logo then
            block.classes:insert('talk-beside-logo')
        end
    end
    local value = doc.meta['section-eyebrow']
    if not has_sections or value == false or value ~= nil and stringify(value) == 'false' then return end
    local section = ''
    for _, block in ipairs(doc.blocks) do
        if block.t == 'Header' and block.level == 1 then
            section = eyebrow_text(block.content)
        elseif block.t == 'Header' and block.level == 2 and #block.content > 0 then
            block.attributes['data-talk-eyebrow'] = section
        end
    end
end

local function is_blank(block)
    if block.t ~= 'Para' and block.t ~= 'Plain' then return false end
    for _, inline in ipairs(block.content) do
        if inline.t ~= 'Space' and inline.t ~= 'SoftBreak' and inline.t ~= 'LineBreak' then return false end
    end
    return true
end

-- Moves the .source spans and divs of a slide (not those in speaker notes) into one
-- div.talk-sources at the end of the slide, which base.scss pins above the footer.
local function collect_sources(blocks)
    local sources = {}
    local function take(element, content)
        if not element.classes:includes('source') then return nil end
        sources[#sources + 1] = pandoc.Div(content, element.attr)
        return {}, false
    end
    blocks = blocks:walk({
        traverse = 'topdown',
        Div = function(div)
            if div.classes:includes('notes') then return nil, false end
            return take(div, div.content)
        end,
        Span = function(span) return take(span, { pandoc.Plain(span.content) }) end,
    })
    if #sources == 0 then return blocks end
    blocks = blocks:walk({
        Blocks = function(list)
            return list:filter(function(block) return not is_blank(block) end)
        end,
    })
    blocks:insert(pandoc.Div(sources, { class = 'talk-sources' }))
    return blocks
end

local function sources(doc)
    local out, slide = pandoc.Blocks({}), pandoc.Blocks({})
    local function flush()
        out:extend(collect_sources(slide))
        slide = pandoc.Blocks({})
    end
    for _, block in ipairs(doc.blocks) do
        if starts_slide(block) then
            flush()
            out:insert(block)
        else
            slide:insert(block)
        end
    end
    flush()
    doc.blocks = out
end

local function Pandoc(doc)
    sections(doc)
    sources(doc)
    return doc
end

return { { Meta = Meta, Pandoc = Pandoc } }
