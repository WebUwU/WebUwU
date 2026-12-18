"""Generate from anonymous public GitHub data. Never use a personal access token."""
from datetime import date
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/garden'
P, L, B, Y, W = '#ffb2da', '#ccbaff', '#a8e4ff', '#ffe4a9', '#fff3fc'


def read(url):
    with urlopen(Request(url, headers={'User-Agent':'WebUwU-profile','Accept-Language':'en'}), timeout=20) as r:
        return r.read().decode()


def api(path):
    return json.loads(read('https://api.github.com/' + path))


def repositories():
    result = []
    for page in range(1, 21):
        batch = api(f'users/WebUwU/repos?type=owner&per_page=100&page={page}')
        result.extend(r for r in batch if not r['private'] and not r['fork'] and not r['disabled'])
        if len(batch) < 100:
            return result
    raise RuntimeError('Too many pages')


def calendar():
    # Match the public calendar and its exact week boundaries.
    html = read('https://github.com/users/WebUwU/contributions')
    tips = dict(re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>(No|[\d,]+) contributions? on', html))
    days = []
    for tag in re.findall(r'<td [^>]+data-date="[^"]+"[^>]*>', html):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        count = tips[attrs['id']]
        days.append((date.fromisoformat(attrs['data-date']), int(attrs['data-level']),
                     0 if count == 'No' else int(count.replace(',', ''))))
    days.sort()
    if not (365 <= len(days) <= 371 and (days[-1][0]-days[0][0]).days == len(days)-1):
        raise ValueError('Incomplete public calendar')
    return days


def text(x, y, value, size, color=W, anchor='start'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{value}</text>'


def svg(w, h, body, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<title>{title}</title>
<g font-family="Consolas,DejaVu Sans Mono,monospace" font-weight="bold">
{body}
</g></svg>
"""


def panel(w, h, color):
    return f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="#25213f" stroke="#514774" stroke-width="2"/><path fill="{color}" d="M{w-21} 10h3v4h4v3h-4v4h-3v-4h-4v-3h4z"/>'


sprites = {
    'heart': '.pp...pp. pwwp.pppp pwppppppp ppppppppp .ppppppp. ..ppppp.. ...ppp... ....p....',
    'star': '....p.... ...ppp... ...pwp... pppwwpppp .ppppppp. ..ppppp.. ..pp.pp.. .pp...pp.',
    'fork': 'ppp...ppp p.p...p.p ppp...ppp .p.....p. .ppppppp. ....p.... ...ppp... ...p.p... ...ppp...',
    'cat': 'p.......p pp.....pp ppppppppp pwpwwwpwp wwiwwwiww wrwwiwwrw .wwiwiww. ..wwwww..',
    'bottle': '...www... ...p.p... ..p...p.. .p.....p. p..pppppp pwppppppp pwwpppppp .ppppppp. ..ppppp..',
    'moon': '...ppp... ..ppp.... .ppp..... .ppp..... .ppp....w .pppp.... ..ppppppp ...ppppp. ....ppp..',
    'screen': 'ppppppppp p.......p p..w.w..p p..www..p p...w...p p.......p ppppppppp ....p.... ..ppppp..'
}


def sprite(name, x, y, scale, color):
    paths = []
    for key, fill in [('p', color), ('w', W), ('i', '#302648'), ('r', P)]:
        path = ''.join(f'M{j} {i}h1v1h-1z' for i, row in enumerate(sprites[name].split())
                       for j, char in enumerate(row) if char == key)
        if path:
            paths.append(f'<path fill="{fill}" d="{path}"/>')
    return f'<g transform="translate({x} {y}) scale({scale})">' + ''.join(paths) + '</g>'


def garden(days):
    body = panel(864, 168, P) + sprite('cat', 19, 10, 3, L)
    body += text(58, 31, 'my little pixel garden', 19, P)
    body += text(815, 30, f'{sum(n > 0 for _, _, n in days)} active days', 18, L, 'end')
    colors = ['#41395f', '#9386d6', '#bcaaff', '#efa4d5', '#ffd0e3']
    for i, (day, level, _) in enumerate(days):
        x, y = 18 + (i // 7)*15.65, 44 + (i % 7)*13
        body += f'\n<rect x="{x:.1f}" y="{y}" width="13" height="11" rx="2" fill="{colors[level]}"/>'
        if day.day == 1 and 2 <= i//7 <= 50:
            body += text(x, 155, day.strftime('%b').lower(), 15, '#ded5ff')
    return svg(864, 168, body, f'GitHub contributions from {days[0][0]} to {days[-1][0]}')


def stats(total, stars, merged, opened):
    parts = []
    for i, (value, caption, icon, color) in enumerate([
        (total, 'contributions', 'heart', P),
        (stars, 'repo stars', 'star', Y),
        (merged, 'merged prs', 'fork', L),
        (opened, 'open prs', 'moon', B),
    ]):
        card = panel(207, 100, color) + sprite(icon, 22, 16, 4, color)
        card += text(77, 51, value, 37 if value < 10000 else 27, color)
        card += text(103, 82, caption, 20, W, 'middle')
        parts.append(f'<g transform="translate({i*219} 0)">{card}</g>')
    return svg(864, 100, ''.join(parts), 'Profile contributions, public original repo stars and public PRs')


def card(title, subtitle, icon, color):
    body = panel(422, 96, color) + sprite(icon, 20, 25, 5, color)
    body += text(86, 40, title, 23, color) + text(86, 70, subtitle, 18)
    return svg(422, 96, body, title + ' · ' + subtitle)



def pulls(state):
    data = api(f'search/issues?q=author%3AWebUwU+type%3Apr+is%3Apublic+is%3A{state}&per_page=1')
    if data['incomplete_results']:
        raise ValueError('Incomplete PR search')
    return data['total_count']


def upstream():
    from urllib.error import HTTPError
    found = {}
    for key, path in [('mafianet','MafiaHub/MafiaNet/pulls/206'),
                      ('foundations','arcane-mp/foundations/pulls/89')]:
        try:
            pr = api('repos/' + path)
        except HTTPError as exc:
            if exc.code in (404, 410, 451):
                continue
            raise
        if pr['user']['login'] == 'WebUwU':
            found[key] = ('https://github.com/' + path.replace('/pulls/', '/pull/'),
                          'merged' if pr['merged'] else pr['state'])
    return found


def render(days, repos, prs, merged, opened):
    total = sum(n for _, _, n in days)
    stars = sum(r['stargazers_count'] for r in repos)
    files = {'stats': stats(total, stars, merged, opened), 'year': garden(days)}
    languages = {r['language'] for r in repos}
    if 'mafianet' in prs:
        languages.add('C++')
    if 'foundations' in prs:
        languages.add('TypeScript')
    tech = [(lang, icon, color) for lang, icon, color in [
        ('Python','heart',P), ('TypeScript','bottle',B), ('C++','moon',L),
        ('JavaScript','star',Y), ('HTML','screen',P)] if lang in languages]
    tools = ''
    for i, (lang, icon, color) in enumerate(tech):
        x = i * 172 + 12
        tools += sprite(icon, x, 12, 3, color) + text(x+37, 33, lang.lower(), 19, color)
    files['tools'] = svg(172*len(tech) or 1, 49, tools, 'languages')
    links = []

    def add(key, url, title, caption, icon, color):
        files[key] = card(title, caption, icon, color)
        links.append(f'<a href="{url}"><img width="49%" src="./assets/garden/{key}.svg" alt="{title} · {caption}"></a>')

    for repo in repos:
        if repo['id'] == 1161720998 and re.fullmatch(r'[\w.-]+', repo['name']):
            add('heartbeat', 'https://github.com/WebUwU/'+repo['name'],
                'heartbeat', 'pulsoid → discord', 'heart', P)
    if 'mafianet' in prs:
        url, state = prs['mafianet']
        add('network', url, 'mafianet', f'pr #206 · {state}', 'screen', L)
    extra = ''
    if 'foundations' in prs:
        url, state = prs['foundations']
        if len(links) < 2:
            add('spells', url, 'foundations', f'pr #89 · {state}', 'bottle', B)
        else:
            extra = f'<p align="center"><sub>✧ &nbsp; also casting spells in <a href="{url}">foundations #89</a> · {state}</sub></p>'
    banner = (ROOT / 'README.md').read_text(encoding='utf8').splitlines()[0]
    assert 'assets/yuki.svg' in banner
    md = f"""{banner}

<p align="center">
  <b>₍^. .^₎  hi, i'm yuki ♡</b><br>
  <sub>femboy dev · tiny paws · one more tiny fix before bed</sub>
</p>

<p align="center"><img width="92%" src="./assets/garden/tools.svg" alt="{', '.join(a.lower() for a,_,_ in tech)}"></p>

<p align="center">{' '.join(links)}</p>

{extra}

<img width="100%" src="./assets/garden/stats.svg" alt="{total} contributions in the last year · {stars} stars on public original repos · {merged} merged and {opened} open public prs">

<img width="100%" src="./assets/garden/year.svg" alt="public contributions from {days[0][0]} to {days[-1][0]} · {sum(n > 0 for _,_,n in days)} active days">

<p align="center"><sub>♡ &nbsp; <a href="https://github.com/WebUwU/WebUwU/blob/main/scripts/profile.py">grown from public github data</a> · weekly · {days[-1][0]}</sub></p>
"""
    for value in files.values():
        ElementTree.fromstring(value)
    return files, md


if __name__ == '__main__':
    files, md = render(calendar(), repositories(), upstream(), pulls('merged'), pulls('open'))
    OUT.mkdir(exist_ok=True, parents=True)
    for name, value in files.items():
        (OUT / (name+'.svg')).write_text(value, encoding='utf8', newline='\n')
    for obsolete in {'heartbeat', 'network', 'spells'} - files.keys():
        (OUT / (obsolete+'.svg')).unlink(missing_ok=True)
    (ROOT / 'README.md').write_text(md, encoding='utf8', newline='\n')
