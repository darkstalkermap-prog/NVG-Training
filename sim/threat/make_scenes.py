#!/usr/bin/env python3
"""Convert the reviewed scenario script (sim/threat/script.json) into sim/threat/scenes.json for build_audio.py."""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__))
RENDERERS = {'title', 'threat', 'plan', 'org', 'situation', 'movement', 'isr', 'attack', 'idf', 'ambush', 'consolidate',
             'lessons', 'matrix', 'quizintro', 'summary', 'end', 'signature'}
script = json.load(open(os.path.join(D, 'script.json')))
extra = json.load(open(os.path.join(D, 'extra.json'))) if os.path.exists(os.path.join(D, 'extra.json')) else {}
def clean(t): return re.sub(r'\s+', ' ', t.replace('—', ', ').replace('–', '-')).strip()
quiz = [s for s in script['scenes'] if s.get('quiz') and re.fullmatch(r'q\d+', s['id'])]
dec = [s for s in script['scenes'] if s.get('decision') and re.fullmatch(r'd\d+', s['id'])]
scenes = []
for s in script['scenes']:
    sc = {'id': s['id'], 'type': s['id'] if s['id'] in RENDERERS else 'cards', 'kind': s.get('kind', 'info'), 'title': s['title'],
          'ref': s.get('ref', ''), 'text': clean(s['narration']), 'onscreen': [clean(b) for b in s.get('onscreen', [])]}
    if s in quiz:
        if not any(x['id'] == 'quizintro' for x in scenes):
            scenes.append({'id': 'quizintro', 'type': 'quizintro', 'kind': 'info', 'section': 'KNOWLEDGE CHECK', 'title': 'Knowledge Check', 'ref': '',
                           'text': f'Knowledge check. {len(quiz)} questions. Answer each one before the answer appears, and pause the video if you need more time.', 'onscreen': []})
        q = s['quiz']; num = quiz.index(s) + 1
        sc.update({'type': 'quiz', 'section': 'KNOWLEDGE CHECK', 'title': f'Question {num} of {len(quiz)}', 'num': num, 'of': len(quiz),
                   'question': clean(q['question']), 'choices': [re.sub(r'^[A-D][.)]\s*', '', clean(c)) for c in q['choices']],
                   'answer': q['answer'].strip()[0].upper(), 'pause_after': {'0': 4.0}})
    elif s in dec:
        dd = s['decision']; num = dec.index(s) + 1
        sc.update({'type': 'decision', 'section': 'DECISION POINT', 'dnum': num, 'prompt': clean(dd['prompt']),
                   'options': [re.sub(r'^[A-C][.)]\s*', '', clean(o)) for o in dd['options']], 'recommended': dd['recommended'].strip()[0].upper(),
                   'why': [clean(w) for w in dd.get('why', [])], 'pause_after': {'0': 5.0}})
    if s['id'] in extra: sc.update(extra[s['id']])
    scenes.append(sc)
json.dump({'target_seconds': 0, 'scenes': scenes}, open(os.path.join(D, 'scenes.json'), 'w'), indent=1, ensure_ascii=False)
print(len(scenes), 'scenes;', sum(len(x['text'].split()) for x in scenes), 'words')
