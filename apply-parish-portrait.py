"""Install the owner's selected photograph without modifying search or article content."""
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET

site, source = map(Path, sys.argv[1:])
css_link = re.compile(r'(assets/css/style\.css)(?:\?v=[^"\s]*)?(?=")')
icon = re.compile(r'[ \t]*<div class="hero__art hero__art--wash"[^>]*>\s*</div>\s*\n')
pages = updated = 0
for page in site.rglob('*.html'):
    html = page.read_text(encoding='utf-8')
    if not css_link.search(html):
        continue
    pages += 1
    if page == site/'index.html':
        html, n = icon.subn('', html)
        if n != 1: raise RuntimeError('Homepage hero changed; check the photograph placement.')
    # Reuse the old sky preload's page-relative prefix, avoiding redundant image downloads.
    html = re.sub(r'<link\b(?=[^>]*\brel="preload")(?=[^>]*\bhref="[^"]*img/smolensk-dionisy\.webp(?:\?[^"]*)?")[^>]*>\s*', '', html)
    html = re.sub(r'(<link\b(?=[^>]*\brel="preload")[^>]*\bhref="[^"]*assets/img/)sky\.jpg(?:\?[^"]*)?(")', r'\1parish-sunlit-portrait.webp\2', html)
    html, n = css_link.subn(r'\1?v=parish-portrait-5',html)
    if n != 1: raise RuntimeError(f'Unexpected stylesheet count: {page}')
    # If applying to an already built preview, the previous photograph is no longer displayed.
    html = re.sub(r'[ \t]*<a class="footer__photo-source"[^>]*>[^<]*</a>', '', html)
    page.write_text(html, encoding='utf-8')
    updated += n
if updated != pages or pages < 92:
    raise RuntimeError(f'Only {updated} visible pages updated.')
if len(ET.parse(site/'sitemap.xml').findall('.//{*}loc')) < 92:
    raise RuntimeError('Unexpected sitemap size.')
shutil.copyfile(source/'parish-sunlit-portrait.webp', site/'assets/img/parish-sunlit-portrait.webp')
with (site/'assets/css/style.css').open('a', encoding='utf-8') as out:
    out.write('\n'+(source/'parish-portrait.css').read_text(encoding='utf-8')+'\n')
print(f'Updated portrait theme on {updated} pages.')
