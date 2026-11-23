-- Stops the render when a talk lacks a mandatory front-matter field. It runs for every document
-- of the project (see _quarto.yml), not only the talk formats, so it also catches a missing
-- `format`, which Quarto would otherwise render as a plain HTML page.

local REQUIRED = { 'title', 'subtitle', 'author', 'event', 'date' }
local FORMATS = 'cern-light-revealjs, cern-dark-revealjs, cern-fcc-light-revealjs, cern-fcc-dark-revealjs'

local function Meta(meta)
    local missing = {}
    for _, key in ipairs(REQUIRED) do
        -- only the subtitle may be empty
        if meta[key] == nil or key ~= 'subtitle' and pandoc.utils.stringify(meta[key]) == '' then missing[#missing + 1] = key end
    end
    -- set by the talk formats only, see _extensions/*/_extension.yml
    if meta['talk-brand'] == nil then missing[#missing + 1] = 'format' end
    if #missing == 0 then return nil end
    local file = pandoc.path.make_relative(quarto.doc.input_file, quarto.project.directory)
    -- stdout, because Quarto repeats whatever a failed pandoc run wrote to stderr
    io.stdout:write(file .. ' lacks front matter: ' .. table.concat(missing, ', ') .. '\n'
        .. '  every talk needs title, subtitle (subtitle: "" for none), author, event, date and format,\n'
        .. '  where format is one of ' .. FORMATS .. '\n')
    os.exit(1)
end

return { { Meta = Meta } }
