-- Shared filter of the talk formats (cern-light, cern-dark, cern-fcc-light, cern-fcc-dark).
--
--  * builds the footer bar (logo | author | event | date | slide number) from the
--    document metadata; talk.js places it on the slides
--  * provides the logo and author fields used by the title slide partial
--  * gives section slides (level-1 headings) the brand background colour
--  * ships the Inter font and talk.js with the rendered deck

local stringify = pandoc.utils.stringify

local LOGOS = quarto.utils.resolve_path('../../assets/logos')
local FONTS = '../../assets/fonts/inter'
local MIME = { svg = 'image/svg+xml', png = 'image/png', jpg = 'image/jpeg', jpeg = 'image/jpeg' }

local section_background = nil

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

local function concat(names)
    if #names == 0 then return nil end
    return table.concat(names, ', ')
end

local function join(value)
    if value == nil then return nil end
    if not is_list(value) then return stringify(value) end
    local parts = {}
    for _, item in ipairs(value) do parts[#parts + 1] = stringify(item) end
    return concat(parts)
end

local function author_names(meta)
    local names = {}
    for _, author in ipairs(meta['by-author'] or {}) do
        if author.name and author.name.literal then names[#names + 1] = stringify(author.name.literal) end
    end
    return concat(names) or join(meta.author)
end

local function institutes(meta)
    if meta.institute then return join(meta.institute) end
    local names = {}
    for _, affiliation in ipairs(meta['by-affiliation'] or {}) do
        if affiliation.name then names[#names + 1] = stringify(affiliation.name) end
    end
    return concat(names)
end

-- a brand logo is a file name or a list of them, shown side by side
local function logos(value)
    if value == nil then return '' end
    local out = {}
    for _, name in ipairs(is_list(value) and value or { value }) do
        local uri = logo_uri(name)
        if uri then out[#out + 1] = '<img src="' .. uri .. '" alt="">' end
    end
    return table.concat(out)
end

local function footer_item(class, content)
    if content == nil or content == '' then return '' end
    return '<span class="talk-footer-item talk-footer-' .. class .. '">' .. content .. '</span>'
end

local function Meta(meta)
    if not quarto.doc.is_format('revealjs') then return nil end
    local brand = meta['talk-brand'] or {}
    if brand['section-background'] then section_background = stringify(brand['section-background']) end
    
    local authors = author_names(meta)
    if authors then meta['talk-authors'] = pandoc.Inlines({ pandoc.Str(authors) }) end
    local institute = institutes(meta)
    if institute then meta['talk-institutes'] = pandoc.Inlines({ pandoc.Str(institute) }) end
    meta['talk-title-logo'] = pandoc.RawInline('html', logos(brand['title-logo']))
    
    local short_author = meta['short-author'] and html(meta['short-author']) or html(meta['talk-authors'])
    local footer = '<template id="talk-footer"><div class="talk-footer">'
    .. '<span class="talk-footer-logo">'
    .. '<span class="talk-logo-default">' .. logos(brand['logo']) .. '</span>'
    .. '<span class="talk-logo-inverse">' .. logos(brand['logo-inverse']) .. '</span>'
    .. '</span>'
    .. footer_item('author', short_author)
    .. footer_item('event', html(meta['short-event'] or meta['event']))
    .. footer_item('date', html(meta['date']))
    .. '<span class="talk-footer-number"></span>'
    .. '</div></template>'
    quarto.doc.include_text('after-body', footer)
    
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

local function Header(header)
    if header.level ~= 1 or section_background == nil then return nil end
    for name, _ in pairs(header.attributes) do
        if name:match('background') then return nil end
    end
    header.attributes['background-color'] = section_background
    return header
end

return { { Meta = Meta }, { Header = Header } }
