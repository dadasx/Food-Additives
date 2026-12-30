"""Check the Compose design contract using only the Python standard library."""
from pathlib import Path
import re
import sys

skill = Path(__file__).resolve().parents[1]
root = skill.parents[2]
rules = re.compile(r'\b\d+(?:\.\d+)?\s*\.\s*(?:dp|sp|em)\b|\b(?:Dp|TextUnit|RoundedCornerShape|TextStyle|Color)\s*\(|\bColor\.[A-Z]\w*|\b(?:fontSize|lineHeight|letterSpacing)\s*=')


def luminance(hex_color):
    channels = [int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
    return sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def check_contrast(source):
    """Check opaque text/surface pairs used on Guide cards, including selected list rows."""
    issues = []
    pairs = [(text, bg) for text in ('onSurface', 'onSurfaceVariant', 'primary')
             for bg in ('surface', 'background', 'primaryContainer')]
    pairs += [('onPrimaryContainer', 'primaryContainer'), ('onSecondaryContainer', 'secondaryContainer'),
              ('onPrimary', 'primary')]
    for theme in ('light', 'dark'):
        body = source.partition(theme + 'ColorScheme(')[2].split('\n    )', 1)[0]
        colors = dict(re.findall(r'(\w+)\s*=\s*Color\(0xFF([\da-fA-F]{6})\)',
                                 body.replace('Color.White', 'Color(0xFFFFFFFF)')))
        for text, bg in pairs:
            if text not in colors or bg not in colors:
                issues.append(f'Missing opaque tokens for {theme} {text}/{bg}')
                continue
            low, high = sorted([luminance(colors[text]), luminance(colors[bg])])
            ratio = (high + 0.05) / (low + 0.05)
            if ratio < 4.5:
                issues.append(f'{theme} {text}/{bg} contrast {ratio:.3f} < 4.5')
    return issues


def check():
    issues = []
    spec = (skill/'SKILL.md').read_text()
    if not spec.startswith('---\nname: guide-ui\ndescription: ') or '\n---\n' not in spec:
        issues.append('Invalid skill front matter')
    for doc, words in [('AGENTS.md', ['DESIGN.md', '$guide-ui']), ('DESIGN.md', ['GuideTokens', '840', '截圖'])]:
        for word in words:
            if word not in (root/doc).read_text():
                issues.append(f'{doc} missing {word}')
    tokens = root/'app/src/main/java/com/foodadditiveguide/app/DesignTokens.kt'
    if not tokens.is_file():
        issues.append('DesignTokens.kt missing')
    else:
        issues.extend(check_contrast(tokens.read_text()))
    files = [f for folder in ('main', 'debug', 'release') for f in (root/'app/src'/folder).rglob('*.kt')]
    for path in files:
        if path == tokens:
            continue
        for i, line in enumerate(path.read_text().splitlines(), 1):
            if rules.search(line):
                issues.append(f'{path.relative_to(root)}:{i} use GuideTokens or MaterialTheme | {line.strip()}')
    if issues:
        sys.exit('\n'.join(issues))
    print(f'guide-ui OK | {len(files)} Kotlin files | visual review still required')


if __name__ == '__main__':
    check()
