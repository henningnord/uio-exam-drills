# Builds dist/: index.html (the page), cards.json and diagrams.json.
# Run tools/render.html in a browser first so build/diagrams.json is fresh.
import base64, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
C = lambda *p: os.path.join(HERE, *p)

EXPECTED = {'intro': 23, 'security': 11, 'replication': 27, 'loadbalancing': 40, 'cyberforaging': 8,
            'simulators': 29, 'containers': 21, 'healthcare': 33}
ORDER = ['intro', 'security', 'replication', 'loadbalancing', 'cyberforaging', 'simulators', 'containers', 'healthcare', 'project']

# Diagram shown on the back of a card: (topic, question number) -> diagram key
BACK = {
    ('intro', 1): 'fogTiers', ('intro', 4): 'stackServices', ('intro', 5): 'stackServices',
    ('intro', 17): 'paradigmHops', ('intro', 21): 'cloudlet',
    ('replication', 3): 'remoteVsMaster', ('replication', 9): 'sessionMW', ('replication', 14): 'sessionMW',
    ('replication', 15): 'staging', ('replication', 17): 'monotonicReads',
    ('cyberforaging', 1): 'offload', ('cyberforaging', 8): 'staging',
    ('loadbalancing', 6): 'ecmpCollision', ('loadbalancing', 10): 'fatTree', ('loadbalancing', 11): 'fatTree',
    ('loadbalancing', 14): 'vl2', ('loadbalancing', 19): 'bcube', ('loadbalancing', 22): 'dcell',
    ('loadbalancing', 36): 'lbProcedures',
    ('simulators', 10): 'ifogsimLayers', ('simulators', 13): 'cloudsimsdnLayers', ('simulators', 15): 'yafs', ('simulators', 17): 'emufog',
    ('containers', 8): 'containerVsVm', ('containers', 13): 'dockerFlow',
    ('healthcare', 6): 'hcOffload', ('healthcare', 7): 'latencyPaths',
}
# Figure the question itself refers to, shown on the front
FRONT = {('security', 10): 'securityThreats', ('loadbalancing', 40): 'lbTaxonomy',
         ('healthcare', 31): 'hcScenarios', ('healthcare', 32): 'hcScenarios', ('healthcare', 33): 'hcScenarios'}

subprocess.run([sys.executable, C('content', 'project.py')], check=True)
# Freshly rendered diagrams if tools/render.html has been run, otherwise the committed ones.
diagrams = json.load(open(C('build', 'diagrams.json') if os.path.exists(C('build', 'diagrams.json')) else C('diagrams.json')))

cards = []
for topic in ORDER:
    items = json.load(open(C('content', topic + '.json')))
    if topic in EXPECTED and len(items) != EXPECTED[topic]:
        sys.exit(f'{topic}: expected {EXPECTED[topic]} cards, got {len(items)}')
    for i, it in enumerate(items, 1):
        if topic != 'project' and it['n'] != i:
            sys.exit(f'{topic}: card {i} has n={it["n"]}')
        card = {'id': f'{topic}-{it["n"]}', 'topic': topic, 'n': it['n'], 'q': it['q'].strip(),
                'a': it['a'].strip(), 'explain': it['explain'].strip(), 'src': it.get('src', '')}
        if topic == 'project':
            card['part'] = it['part']
            if it.get('diagram'): card['diagram'] = it['diagram']
        else:
            if (topic, it['n']) in BACK: card['diagram'] = BACK[(topic, it['n'])]
            if (topic, it['n']) in FRONT: card['front_diagram'] = FRONT[(topic, it['n'])]
        if topic == 'cyberforaging' and it['n'] == 5:
            rows = ['Network bandwidth', 'Network latency', 'Disparity between compute resources', 'Granularity of computation',
                    'Parallelism in computation', 'Memory/storage requirements', 'Size of inputs/outputs', 'Load on remote computers',
                    'Wireless network power', 'Sensitivity of activity']
            card['front_table'] = {'cols': ['Factor', 'Favourable for the cloud', 'Favourable for the fog'], 'rows': rows}
            card['src'] += ' — the slide leaves the cells blank; values follow Flinn\'s Cyber Foraging book, double-check them'
        for k in ('diagram', 'front_diagram'):
            if card.get(k) and card[k] not in diagrams:
                sys.exit(f'{card["id"]}: unknown diagram {card[k]}')
        cards.append(card)

unused = set(diagrams) - {c.get('diagram') for c in cards} - {c.get('front_diagram') for c in cards} - {'fogTiers'}
if unused: print('unused diagrams:', unused)

os.makedirs(C('dist'), exist_ok=True)
font = base64.b64encode(open(C('assets', 'Virgil.woff2'), 'rb').read()).decode()
face = '@font-face{font-family:"Virgil";src:url(data:font/woff2;base64,' + font + ') format("woff2");font-display:block}'
template = open(C('app.html')).read().replace('/*VIRGIL*/', face)
# The Artifact copy cannot reach Convex (its sandbox blocks outside connections), so live rooms are off there.
page = template
open(C('dist', 'index.html'), 'w').write(page)

# GitHub Pages copy at the repo root, with live rooms on.
# Production Convex deployment for the live rooms (a public client URL, safe to commit).
# Set CONVEX_URL to test against another deployment, e.g. the dev one in .env.local.
convex_url = os.environ.get('CONVEX_URL') or 'https://vivid-porpoise-299.convex.cloud'
if not convex_url.startswith('https://'):
    sys.exit('Set CONVEX_URL (or deploy Convex so .env.local has it) before building the GitHub Pages copy.')
pages = template.replace('const LIVE = /*LIVE*/false;', 'const LIVE = true;').replace('/*CONVEX_URL*/', convex_url)
assert 'const LIVE = true;' in pages
open(C('index.html'), 'w').write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n</head>\n<body>\n' + pages + '\n</body>\n</html>\n')
for folder in (C('dist'), HERE):
    json.dump(cards, open(os.path.join(folder, 'cards.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(diagrams, open(os.path.join(folder, 'diagrams.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
# Local preview with a document skeleton (the Artifact host adds one when publishing).
open(C('dist', 'local.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + page + '</body></html>')

by = {t: sum(c['topic'] == t for c in cards) for t in ORDER}
print(len(cards), 'cards', by, '| exam total', len(cards) - by['project'])
print('sizes KB:', {f: round(os.path.getsize(C('dist', f)) / 1024) for f in ('index.html', 'cards.json', 'diagrams.json')})
