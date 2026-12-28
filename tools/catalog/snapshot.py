"""Acquire public official snapshots. No credentials and no assumed dataset API."""
import argparse
import hashlib
import json
import re
import html
from datetime import datetime, timezone
from urllib.parse import urlsplit
from urllib.request import urlopen
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'data/raw'
REGISTRY = json.loads((ROOT / 'data/curated/registry.json').read_text())
HOSTS = {urlsplit(url).hostname for url in REGISTRY.values()} | {
    'api.data.gov.tw', 'data.fda.gov.tw', 'www.fda.gov.tw', 'www.mohw.gov.tw',
    'service.mohw.gov.tw', 'consumer.fda.gov.tw', 'eur-lex.europa.eu', 'www.ecfr.gov'
}

def check(url):
    u = urlsplit(url)
    if u.scheme != 'https' or u.hostname not in HOSTS or u.username or u.password:
        raise ValueError('Unknown official origin')

def fetch(url):
    check(url)
    with urlopen(url, timeout=40) as response:
        check(response.url)
        raw = response.read()
        info = dict(url=url, resolved=response.url, etag=response.headers.get('ETag'),
                    retrieved_at=int(datetime.now(timezone.utc).timestamp()*1000),
                    sha256=hashlib.sha256(raw).hexdigest(), license_note=None)
    RAW.mkdir(exist_ok=True, parents=True)
    path = RAW / info['sha256']
    if not path.exists():
        with path.open('xb') as f:
            f.write(raw)
        path.chmod(0o444)
    if hashlib.sha256(path.read_bytes()).hexdigest() != info['sha256']:
        raise ValueError('Damaged snapshot')
    with (RAW/'history.jsonl').open('a', encoding='utf8') as f:
        f.write(json.dumps(info, ensure_ascii=False)+'\n')
    print(path)
    return raw

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', choices=REGISTRY)
    parser.add_argument('--resource', help='A link confirmed in this source metadata')
    args = parser.parse_args()
    page = html.unescape(fetch(REGISTRY[args.source]).decode('utf-8-sig')).replace('\\u002F','/').replace('\\/','/')
    urls = set(re.findall(r"""https://[^"'<>\s\\]+""", page))
    if args.resource:
        if args.resource not in urls:
            raise ValueError('Resource not found in official metadata')
        fetch(args.resource)
    else:
        print('\n'.join(sorted(u for u in urls if urlsplit(u).hostname in HOSTS)))
