"""Print a rendered reveal.js deck to PDF with a headless Chromium-based browser.

The browser is driven over the DevTools protocol instead of `--print-to-pdf`, because reveal.js
builds its print layout asynchronously and the PDF must only be taken once that has finished.
"""

import base64
import json
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import websocket

# last line waits for plotly figures: plotted, with no asynchronous drawing step left (plotly keeps those in _promises)
READY = """
document.querySelectorAll('.reveal .slides .pdf-page').length > 0
  && document.fonts.status === 'loaded'
  && Array.from(document.images).every((image) => image.complete)
  && (window.MathJax === undefined || window.talkMathReady === true)
  && Array.from(document.querySelectorAll('.plotly-graph-div'))
    .every((plot) => plot._fullLayout && plot._promises.length === 0)
"""


class Session:
    def __init__(self, url: str):
        self.socket = websocket.create_connection(url, suppress_origin=True)
        self.count = 0

    def call(self, method: str, **params) -> dict:
        self.count += 1
        self.socket.send(json.dumps({'id': self.count, 'method': method, 'params': params}))
        while True:
            message = json.loads(self.socket.recv())
            if message.get('id') == self.count:
                if 'error' in message:
                    raise RuntimeError(f'{method}: {message["error"]}')
                return message['result']

    def evaluate(self, expression: str):
        return self.call('Runtime.evaluate', expression=expression, returnByValue=True)['result'].get('value')


def _wait(condition, timeout: float, what: str):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = condition()
        if value:
            return value
        time.sleep(0.2)
    raise TimeoutError(f'timed out waiting for {what}')


def _debug_port(profile: Path):
    # written by the browser once the DevTools server is up
    port_file = profile / 'DevToolsActivePort'
    return int(port_file.read_text().split()[0]) if port_file.exists() else None


def _page_target(port: int):
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/json') as response:
            targets = json.load(response)
    except OSError:
        return None
    return next((t['webSocketDebuggerUrl'] for t in targets if t['type'] == 'page'), None)


def print_pdf(browser: str, html: Path, pdf: Path, timeout: float = 90) -> None:
    with tempfile.TemporaryDirectory() as profile:
        # a throwaway profile keeps this instance separate from a browser that is already running
        command = [
            browser,
            '--headless',
            '--disable-gpu',
            '--remote-debugging-port=0',
            f'--user-data-dir={profile}',
            'about:blank',
        ]
        process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        try:
            port = _wait(lambda: _debug_port(Path(profile)), 30, 'the browser to start')
            session = Session(_wait(lambda: _page_target(port), 30, 'a browser page'))
            session.call('Page.enable')
            session.call('Page.navigate', url=f'{html.as_uri()}?print-pdf')
            _wait(lambda: session.evaluate(READY), timeout, 'the print layout')
            result = session.call(
                'Page.printToPDF', printBackground=True, preferCSSPageSize=True, displayHeaderFooter=False
            )
            pdf.write_bytes(base64.b64decode(result['data']))
        finally:
            process.terminate()
            process.wait(timeout=10)
