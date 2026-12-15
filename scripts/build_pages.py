"""Build the six industry pages and the homepage industry list from data/products.json.

Run from the repo root after editing the data or the template:
    python scripts/build_pages.py
"""
import hashlib
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DOWNLOAD = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v12M6 11l6 6 6-6M5 20h14"/></svg>'
# Fingerprint in the stylesheet URL: a CSS change gets a new URL, so no cache (phone or CDN)
# serves new HTML with old CSS, and the path itself never changes, so old cached pages still find it.
CSS_URL = re.compile(r'(css/site\.css)(\?v=[0-9a-f]+)?"')


def stamp_css(html, version):
    html, n = CSS_URL.subn(rf'\1?v={version}"', html)
    assert n == 1, 'expected exactly one css/site.css link'
    return html


ARROW = '<svg class="arrow" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def product_card(code, p):
    facts = ''.join(f'<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>' for k, v in p['facts'].items())
    facts_html = f'\n                    <dl class="facts">{facts}</dl>' if facts else ''
    subject = quote(f"{p['name']} sample request")
    return f'''            <article class="product">
                <div class="product-id">
                    <span class="code">{escape(code)}</span>
                    <h2>{escape(p['name'])}</h2>
                    <span class="type">{escape(p['type'])}</span>
                </div>
                <div class="product-body">
                    <p>{escape(p['description'])}</p>{facts_html}
                </div>
                <div class="product-actions">
                    <a class="btn btn-line" href="../{quote(p['tds_path'])}" target="_blank" rel="noopener">{DOWNLOAD}Data sheet</a>
                    <a class="btn btn-accent" href="mailto:info@alyarmouk-chemicals.com?subject={subject}">Request sample</a>
                </div>
            </article>'''


def build():
    data = json.loads((ROOT / 'data/products.json').read_text(encoding='utf-8'))
    products, industries = data['products'], data['industries']
    template = (ROOT / 'templates/subpage-template.html').read_text(encoding='utf-8')
    # Line endings normalised so a Windows checkout gets the same version as the deployed file
    css_version = hashlib.sha256((ROOT / 'css/site.css').read_bytes().replace(b'\r\n', b'\n')).hexdigest()[:8]

    for ind in industries:
        missing = [c for c in ind['products'] if c not in products]
        assert not missing, f"{ind['file']}: unknown product codes {missing}"
        current = ' aria-current="page"'
        tabs = '\n'.join(
            f'                <a href="{quote(o["file"])}"{current if o is ind else ""}>{escape(o["tab"])}</a>'
            for o in industries)
        page = (template
                .replace('{{title_q}}', quote(ind['title']))
                .replace('{{title}}', escape(ind['title']))
                .replace('{{blurb}}', escape(ind['blurb']))
                .replace('{{n}}', ind['n'])
                .replace('{{tabs}}', tabs)
                .replace('{{products}}', '\n'.join(product_card(c, products[c]) for c in ind['products'])))
        assert '{{' not in page, f"{ind['file']}: unfilled placeholder"
        page = stamp_css(page, css_version)
        (ROOT / 'Sub pages' / ind['file']).write_text(page, encoding='utf-8', newline='\n')

    rows = '\n'.join(f'''                    <li><a class="industry" href="Sub%20pages/{quote(ind['file'])}">
                        <span class="hex"><span>{ind['n']}</span></span>
                        <span class="industry-text"><span class="industry-name">{escape(ind['title'])}</span><span class="industry-desc">{escape(ind['blurb'])}</span></span>
                        {ARROW}
                    </a></li>''' for ind in industries)
    index_path = ROOT / 'index.html'
    index = index_path.read_text(encoding='utf-8')
    index, count = re.subn(r'(<!-- industries:start[^>]*-->\n).*?(<!-- industries:end -->)',
                           lambda m: m.group(1) + rows + '\n' + m.group(2), index, flags=re.S)
    assert count == 1, 'industries markers not found in index.html'
    index = stamp_css(index, css_version)
    index_path.write_text(index, encoding='utf-8', newline='\n')
    print(f'Built {len(industries)} industry pages and the homepage list')


if __name__ == '__main__':
    build()
