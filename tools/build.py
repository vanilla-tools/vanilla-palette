"""Build the offline page from the HTML template, app version and JASC palette."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RAMP_NAMES = (
    'Gray', 'Warm gray', 'Dusty rose', 'Sage', 'Skin', 'Brown / gold', 'Yellow', 'Red',
    'Pink', 'Magenta', 'Purple', 'Blue', 'Azure', 'Teal', 'Green', 'Olive',
)


def read_ramps():
    path = ROOT / 'palettes/inperfect-128.pal'
    rows = path.read_text(encoding='ascii').splitlines()
    if rows[:3] != ['JASC-PAL', '0100', '128'] or len(rows[3:]) != 128:
        raise ValueError(f'{path} must be a 128-color JASC-PAL 0100 file')
    colors = []
    for line, row in enumerate(rows[3:], start=4):
        rgb = row.split()
        if len(rgb) != 3 or any(not v.isdecimal() or int(v) > 255 for v in rgb):
            raise ValueError(f'{path}:{line}: expected three RGB values in 0..255')
        colors.append(bytes(map(int, rgb)).hex())
    return [[name, colors[i*8:i*8+8]] for i, name in enumerate(RAMP_NAMES)]


def render_page(*, preview=False):
    version = (ROOT / 'VERSION').read_text(encoding='ascii').strip()
    if not re.fullmatch(r'(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}', version):
        raise ValueError('VERSION must contain major.minor.patch without leading zeros')
    page = (ROOT / 'src/index.html').read_text(encoding='utf-8')
    if page.count('@@VERSION@@') != 1 or page.count('@@RAMPS@@') != 1:
        raise ValueError('Expected one version and one palette marker in src/index.html')
    page = page.replace('@@VERSION@@', version).replace('@@RAMPS@@', json.dumps(read_ramps()))
    if preview:
        return page
    page, meta = re.subn(r'<!--@host-->.*?<!--/@host-->\n?', '', page, flags=re.S)
    page, blocks = re.subn(r'/\*@host:start\*/.*?/\*@host:end\*/\n?', '', page, flags=re.S)
    if meta != 1 or blocks != 2 or '@host' in page or 'claude' in page.lower():
        raise ValueError('Check the preview host markers in src/index.html')
    return page


if __name__ == '__main__':
    page = render_page()
    target = ROOT / 'dist/vanilla-palette.html'
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(page.encode('utf-8'))
    print(f'Built {target.relative_to(ROOT)}')
