"""Junta os ficheiros acoes/**/*.json em data.json (determinístico: sem data/hora)."""
import json, pathlib

acoes = []
for f in sorted(pathlib.Path('acoes').rglob('*.json')):
    try:
        a = json.loads(f.read_text(encoding='utf-8'))
        if isinstance(a, dict) and a.get('id') and a.get('tipo'):
            acoes.append(a)
    except Exception:
        pass
acoes.sort(key=lambda a: (str(a.get('ts', '')), a['id']))

ev, vao = {}, {}
for a in acoes:
    t = a['tipo']
    if t == 'evento' and isinstance(a.get('evento'), dict) and a['evento'].get('id'):
        i = a['evento']['id']
        ev[i] = dict(a['evento'], autor=a.get('autor', ''))
        vao.setdefault(i, set())
    elif t == 'editar' and a.get('evento', {}).get('id') in ev:
        ev[a['evento']['id']].update(a['evento'])
    elif t == 'apagar':
        ev.pop(a.get('evento'), None)
    elif t == 'vou' and a.get('evento') in ev:
        vao[a['evento']].add(a.get('nome', '')[:40])
    elif t == 'naovou' and a.get('evento') in ev:
        vao[a['evento']].discard(a.get('nome', '')[:40])

eventos = []
for i, e in ev.items():
    e['vao'] = sorted(n for n in vao.get(i, ()) if n)
    eventos.append(e)
eventos.sort(key=lambda e: (e.get('data', ''), e.get('nome', '')))

out = {'eventos': eventos, 'aplicados': sorted(a['id'] for a in acoes)}
pathlib.Path('data.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
