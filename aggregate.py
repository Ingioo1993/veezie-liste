"""Merge plain-text lists, retaining the last successful response per source."""
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'cache'
LIMIT = 1024 * 1024


def normalize(line):
    line = line.strip().lstrip('\ufeff').strip()
    if not line or line.startswith('#') or any(c.isspace() or ord(c) < 32 for c in line):
        return None
    try:
        u = urlsplit(line)
        if u.scheme.lower() not in ('http', 'https') or not u.hostname or u.username or u.password:
            return None
        if '.' not in u.hostname or any(c in u.netloc for c in '<>\\'):
            return None
        port = u.port
        netloc = u.hostname.lower()
        if port and (u.scheme, port) not in [('http', 80), ('https', 443)]:
            netloc += f':{port}'
        from urllib.parse import urlunsplit
        return urlunsplit((u.scheme.lower(), netloc, u.path or '', u.query, '')).rstrip('/') if not u.query else urlunsplit((u.scheme.lower(), netloc, u.path, u.query, ''))
    except ValueError:
        return None


def parse(body):
    if body.lstrip().startswith('<') or '<html' in body.lower() or body.lstrip().startswith('#EXTM3U'):
        raise ValueError('HTML o playlist M3U invece di testo semplice')
    urls = list(dict.fromkeys(u for line in body.splitlines() if (u := normalize(line))))
    if not urls:
        raise ValueError('Nessun URL valido')
    return urls


def fetch(source):
    req = Request(source, headers={'User-Agent': 'VeezieListAggregator/1.0', 'Accept': 'text/plain, */*;q=0.1'})
    with urlopen(req, timeout=20) as response:
        if response.headers.get_content_type() == 'text/html':
            raise ValueError('Risposta HTML')
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError('Dimensione eccessiva')
    return parse(data.decode('utf-8-sig'))


def main():
    CACHE.mkdir(exist_ok=True)
    sources = list(dict.fromkeys(parse((ROOT / 'sources.txt').read_text(encoding='utf-8'))))
    merged = {}
    report = []
    for source in sources:
        path = CACHE / (hashlib.sha256(source.encode()).hexdigest() + '.txt')
        try:
            urls = fetch(source)
            path.write_text('\n'.join(urls) + '\n', encoding='utf-8')
            status = 'ok'
        except Exception as exc:
            print(f'{source}: {exc}')
            urls = parse(path.read_text(encoding='utf-8')) if path.exists() else []
            status = 'cache' if urls else 'unavailable'
        for url in urls:
            merged[url] = None
        report.append({'source': source, 'status': status, 'count': len(urls)})
    if not merged:
        raise SystemExit('Nessuna fonte disponibile: lista precedente non modificata')
    (ROOT / 'lista_unificata.txt').write_text('\n'.join(merged) + '\n', encoding='utf-8')
    (ROOT / 'report.json').write_text(json.dumps({'updated_utc': datetime.now(timezone.utc).isoformat(), 'unique_count': len(merged), 'sources': report}, indent=2) + '\n', encoding='utf-8')
    print(f'{len(merged)} URL unici')


if __name__ == '__main__':
    main()
