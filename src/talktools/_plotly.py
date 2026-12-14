import plotly.io as pio
from plotly.io.base_renderers import MimetypeRenderer
from plotly.offline import get_plotlyjs

from talktools._matplotlib import figsize
from talktools.palettes import palette

TEMPLATE = 'talk'
TRANSPARENT = 'rgba(0, 0, 0, 0)'
FONT = 'Inter, sans-serif'


def raw_html(html: str) -> dict:
    return {'text/markdown': f'```{{=html}}\n{html}\n```'}


class OfflineRenderer(MimetypeRenderer):
    """Figures for Quarto that need no network: plotly.js is inlined once before the first figure.

    Quarto's own `notebook` renderers load plotly.js, MathJax, etc from a CDN. Quarto also adds require.js and jQuery
    from a CDN to every page with an HTML output. Both are avoided through Markdown output with raw HTML.
    """

    def activate(self):
        from IPython.display import display

        display(raw_html(f'<script>{get_plotlyjs()}</script>'), raw=True)

    def to_mimebundle(self, fig_dict):
        return raw_html(pio.to_html(fig_dict, include_plotlyjs=False, full_html=False, validate=False))


def template(name: str | None = None) -> dict:
    """Plotly template of a talk style; sizes are slide pixels, the point sizes of base.mplstyle times 4/3."""
    p = palette(name)
    width, height = (round(96 * inches) for inches in figsize())
    axis = {
        'showline': True,
        'linecolor': p.muted,
        'linewidth': 1.2,
        'ticks': 'outside',
        'tickcolor': p.muted,
        'ticklen': 6,
        'tickwidth': 1.2,
        'gridcolor': p.rule,
        'zeroline': False,
        'automargin': True,
        'title': {'font': {'size': 20}, 'standoff': 10},
    }
    layout = {
        'colorway': p.cycle,
        'font': {'family': FONT, 'size': 18, 'color': p.fg},
        'title': {
            'font': {'size': 20, 'weight': 'bold'},
            'x': 0,
            'xref': 'paper',
            'y': 1,
            'yref': 'paper',
            'yanchor': 'bottom',
            'pad': {'b': 16},
        },
        'paper_bgcolor': TRANSPARENT,
        'plot_bgcolor': TRANSPARENT,
        # the default size of the matplotlib figures;
        # a fixed size also keeps plotly from sizing a figure on a hidden slide to nothing
        'width': width,
        'height': height,
        'margin': {'l': 10, 'r': 30, 't': 60, 'b': 10},  # room for the last tick label
        'xaxis': axis,
        'yaxis': axis,
        'legend': {'bgcolor': TRANSPARENT},
        'hoverlabel': {'font': {'family': FONT, 'size': 16}, 'namelength': -1},
    }
    return {'layout': layout, 'data': {'scatter': [{'line': {'width': 2.5}}]}}


def use(name: str | None, offline: bool) -> None:
    pio.templates[TEMPLATE] = template(name)
    pio.templates.default = TEMPLATE
    if offline:
        pio.renderers['offline'] = OfflineRenderer()
        pio.renderers.default = 'offline'
