"""Build the two project strips with anonymous, public GitHub REST data."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen
import json


def activity(repo):
    days = Counter()
    seen = set()
    for page in range(1, 51):
        url = (f'https://api.github.com/repos/WebUwU/{repo}/commits'
               f'?author=WebUwU&per_page=100&page={page}')
        with urlopen(url, timeout=20) as response:
            commits = json.load(response)
        for item in commits:
            if item['sha'] in seen:
                raise RuntimeError('History changed while paging. Retry later.')
            seen.add(item['sha'])
            stamp = datetime.fromisoformat(item['commit']['author']['date'])
            days[stamp.astimezone(timezone.utc).date()] += 1
        if 'rel="next"' not in response.headers.get('Link', ''):
            if not days:
                raise RuntimeError('Missing commit history')
            return days
    raise RuntimeError('History exceeded page budget')


def strip(repo, name, color, y):
    days = activity(repo)
    last = max(days)
    summary = f'{days.total()} commits / {len(days)} active day{"s" if len(days) != 1 else ""}'
    print(repo, summary, last)
    yield f'<g transform="translate(0 {y})">'
    yield f'<text x="26" y="29" fill="{color}" font-weight="bold">{name}</text>'
    yield f'<text x="26" y="58">{summary}</text>'
    for index in range(7):
        day = last - timedelta(days=6-index)
        n = days[day]
        fill = color if n else '#393653'
        x = 373 + index * 36
        yield f'<rect x="{x}" y="7" width="31" height="31" rx="8" fill="{fill}"/>'
        if n:
            value = n if n < 100 else '99+'
            yield f'<text x="{x+15.5}" y="29" text-anchor="middle" fill="#221d38" font-size="16" font-weight="bold">{value}</text>'
    yield f'<text x="620" y="61" text-anchor="end" font-size="17">7 days to {last}</text></g>'


def render():
    yield """<svg xmlns="http://www.w3.org/2000/svg" width="648" height="224" viewBox="0 0 648 224">
<title>WebUwU · default branch commits by author date in UTC</title>
<desc>All-time counts. Each strip shows daily commit totals ending on that project's last active day. Empty squares mean zero.</desc>
<rect width="648" height="224" rx="22" fill="#201e36"/>
<g font-family="ui-monospace,Consolas,monospace" font-size="20" fill="#ede5ff">
<path fill="#ffb5d8" d="M27 21h5v-4h7v4h5v-4h7v4h5v9h-5v5h-5v5h-9v-5h-5v-5h-5z"/>
<text x="73" y="36" font-weight="bold" letter-spacing="2">PROJECT PULSE</text>
<path d="M296 29h32l7-9 10 18 12-29 10 20h42" stroke="#bfa9fa" stroke-width="3" fill="none" stroke-linejoin="round"/>
<text x="620" y="35" text-anchor="end" fill="#cbc2e7" font-size="17">ALL TIME / UTC</text>
<path d="M26 54h596M26 134h596" stroke="#45405f"/>"""
    yield from strip('clutchcards', 'clutchcards', '#ffb5d8', 62)
    yield from strip('heartbeat-for-discord', 'heartbeat-for-discord', '#a8ddff', 143)
    yield '</g></svg>'


if __name__ == '__main__':
    Path('assets/pulse.svg').write_text('\n'.join(render()) + '\n', encoding='utf-8', newline='\n')
