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

DEFAULT_HASH = '80fca15cbc75835c7c37e7d428af040e1b252481ecd38258fb1388c8e360fdea'
ev, vao, perfis, ahash = {}, {}, {}, DEFAULT_HASH
for a in acoes:
    t = a['tipo']
    if t == 'evento' and isinstance(a.get('evento'), dict) and a['evento'].get('id'):
        i = a['evento']['id']
        ev[i] = dict(a['evento'], autor=a.get('autor', ''))
        vao.setdefault(i, {})
    elif t == 'editar' and a.get('evento', {}).get('id') in ev:
        ev[a['evento']['id']].update(a['evento'])
    elif t == 'apagar':
        ev.pop(a.get('evento'), None)
    elif t == 'vou' and a.get('evento') in ev:
        vao[a['evento']][a.get('nome', '')[:40]] = str(a.get('dist', ''))[:60]
    elif t == 'perfil' and a.get('nome'):
        if a.get('foto'):
            perfis[a['nome'][:40]] = str(a['foto'])
        else:
            perfis.pop(a['nome'][:40], None)
    elif t == 'restaurar' and isinstance(a.get('eventos'), list):
        if a.get('modo') == 'substituir':
            ev.clear(); vao.clear(); perfis.clear()
        for x in a['eventos']:
            if not isinstance(x, dict) or not x.get('id'):
                continue
            c = {k: v for k, v in x.items() if k != 'vao'}
            ev[x['id']] = c
            vao.setdefault(x['id'], {})
            for v in x.get('vao', []):
                if isinstance(v, dict) and v.get('n'):
                    vao[x['id']][str(v['n'])[:40]] = str(v.get('d', ''))[:60]
        if isinstance(a.get('perfis'), dict):
            perfis.update({str(k)[:40]: str(v) for k, v in a['perfis'].items()})
    elif t == 'adminPin':
        if a.get('antigo') == ahash and len(str(a.get('novo', ''))) == 64:
            ahash = str(a['novo'])
    elif t == 'removerNome':
        n = str(a.get('nome', ''))[:40]
        perfis.pop(n, None)
        for d in vao.values():
            d.pop(n, None)
    elif t == 'naovou' and a.get('evento') in ev:
        vao[a['evento']].pop(a.get('nome', '')[:40], None)

eventos = []
for i, e in ev.items():
    e['vao'] = [{'n': n, 'd': d} for n, d in sorted(vao.get(i, {}).items()) if n]
    eventos.append(e)
eventos.sort(key=lambda e: (e.get('data', ''), e.get('nome', '')))

out = {'adminHash': ahash, 'eventos': eventos, 'perfis': dict(sorted(perfis.items())), 'aplicados': sorted(a['id'] for a in acoes)}
pathlib.Path('data.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
