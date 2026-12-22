"""Scoped, versioned visual patterns embedded in the project's reference cards."""
from __future__ import annotations

import base64
import copy
import html
import json
import re
from pathlib import Path

from .project import DesignBriefError, Project, digest

BLOCK = re.compile(r'^```design-pattern\s*\n(.*?)^```\s*$', re.M | re.S)
STATES = ('candidate', 'approved', 'rejected', 'retired')
TEXT = ('id', 'problem', 'relationship', 'applies', 'avoid', 'scope', 'rationale')
STOP = set('a an and are as at be by design for from in is it new of on or refactor screen screens the this to ui with'.split())


def local(project: Project, rel: str) -> Path:
    if not isinstance(rel, str) or not rel.strip() or Path(rel).is_absolute():
        raise DesignBriefError('use a nonempty project-relative path: %r' % rel)
    path = (project.root / rel).resolve()
    if not path.is_relative_to(project.root.resolve()):
        raise DesignBriefError('path leaves the project: %s' % rel)
    return path


def record_path(project: Project, value: str) -> Path:
    return local(project, value.split('#', 1)[0])


def validate(project: Project, data: dict, snapshot: bool = False) -> None:
    if not isinstance(data, dict):
        raise DesignBriefError('design-pattern must be a JSON object')
    for key in TEXT:
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise DesignBriefError('pattern needs nonempty %s' % key)
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', data['id']):
        raise DesignBriefError('pattern id uses letters, numbers, underscores and hyphens')
    if data.get('status') not in STATES:
        raise DesignBriefError('pattern status is one of: %s' % ', '.join(STATES))
    for key in ('tags', 'implementation', 'consumers'):
        if not isinstance(data.get(key), list) or any(not isinstance(v, str) or not v.strip() for v in data[key]):
            raise DesignBriefError('%s must be a list of nonempty strings' % key)
    if not data['tags']:
        raise DesignBriefError('pattern needs problem-oriented tags')
    for key in ('implementation', 'consumers'):
        for rel in data[key]:
            local(project, rel)
    if not isinstance(data.get('decision', ''), str):
        raise DesignBriefError('decision must be a local record path, optionally with an anchor')
    if data.get('status') == 'approved' and not data.get('decision'):
        raise DesignBriefError('approved pattern needs an explicit decision or successful-reuse record')
    if data.get('decision') and not record_path(project, data['decision']).is_file():
        raise DesignBriefError('pattern decision record is missing: %s' % data['decision'])
    evidence = data.get('evidence')
    if not isinstance(evidence, list) or not evidence:
        raise DesignBriefError('pattern needs evidence with scope and recovery metadata')
    for item in evidence:
        if not isinstance(item, dict):
            raise DesignBriefError('evidence entries must be objects')
        for key in ('path', 'revision', 'recipe', 'state', 'viewport', 'scope'):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise DesignBriefError('evidence needs nonempty %s' % key)
        path = local(project, item['path'])
        if path.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
            raise DesignBriefError('visual evidence must be PNG, JPEG or WebP')
        if item.get('kind') not in ('approved', 'current', 'external'):
            raise DesignBriefError('evidence kind is approved, current or external')
        if item['kind'] == 'approved':
            if not isinstance(item.get('approval'), str) or not item['approval']:
                raise DesignBriefError('approved image needs its own approval record')
            if not record_path(project, item['approval']).is_file():
                raise DesignBriefError('image approval record is missing')
        if snapshot:
            if not path.is_file():
                raise DesignBriefError('cannot snapshot absent evidence: %s' % item['path'])
            item['sha256'] = digest(path.read_bytes())
        elif not re.fullmatch(r'[a-f0-9]{64}', str(item.get('sha256', ''))):
            raise DesignBriefError('evidence needs a frozen sha256; use record-pattern')
    deps = data.get('dependencies')
    if not isinstance(deps, dict) or not deps:
        raise DesignBriefError('dependencies must name the files whose changes require revalidation')
    if not set(data['implementation']).issubset(deps):
        raise DesignBriefError('implementation files must also be tracked dependencies')
    for rel, sha in list(deps.items()):
        path = local(project, rel)
        if snapshot:
            if not path.is_file():
                raise DesignBriefError('cannot snapshot absent dependency: %s' % rel)
            deps[rel] = digest(path.read_bytes())
        elif not re.fullmatch(r'[a-f0-9]{64}', str(sha)):
            raise DesignBriefError('dependencies need frozen sha256 values; use record-pattern')
    if 'supersedes' in data and (not isinstance(data['supersedes'], str) or not data['supersedes']):
        raise DesignBriefError('supersedes must name a previous pattern id')


def load(project: Project) -> list[dict]:
    patterns, ids = [], set()
    for path in sorted(project.path('references').glob('*.md')):
        text = path.read_text(encoding='utf-8')
        blocks = list(BLOCK.finditer(text))
        if len(blocks) != len(re.findall(r'^```design-pattern\b', text, re.M)):
            raise DesignBriefError('%s: unclosed design-pattern block' % project.relative(path))
        for block in blocks:
            try:
                data = json.loads(block.group(1))
                validate(project, data)
            except (ValueError, DesignBriefError) as error:
                raise DesignBriefError('%s: %s' % (project.relative(path), error))
            if data['id'] in ids:
                raise DesignBriefError('duplicate pattern id: %s' % data['id'])
            ids.add(data['id'])
            data['_card'] = project.relative(path)
            data['_line'] = text[:block.start()].count('\n') + 1
            patterns.append(data)
    retired = set()
    for data in patterns:
        previous = data.get('supersedes')
        if previous:
            if previous not in ids or previous == data['id'] or previous in retired:
                raise DesignBriefError('supersedes must name one unique previous pattern: %s' % previous)
            retired.add(previous)
    by_id = {p['id']: p for p in patterns}
    for data in patterns:
        visited, cursor = set(), data
        while cursor.get('supersedes'):
            if cursor['id'] in visited:
                raise DesignBriefError('pattern supersession cycle')
            visited.add(cursor['id'])
            cursor = by_id[cursor['supersedes']]
        data['_superseded'] = data['id'] in retired
    return patterns


def issues(project: Project, data: dict) -> list[str]:
    notes = []
    tracked = [(v['path'], v['sha256'], 'image') for v in data['evidence']]
    tracked += [(rel, sha, 'dependency') for rel, sha in data['dependencies'].items()]
    for rel, sha, kind in tracked:
        path = local(project, rel)
        if not path.is_file():
            notes.append('missing %s: %s' % (kind, rel))
        elif digest(path.read_bytes()) != sha:
            notes.append('changed %s: %s' % (kind, rel))
    for rel in data['consumers']:
        if not local(project, rel).is_file():
            notes.append('missing consumer: %s' % rel)
    return notes


def record(project: Project, card: str, data: dict) -> str:
    path = local(project, card)
    if path.parent != project.path('references').resolve() or not path.name.startswith('ref-') or not path.is_file():
        raise DesignBriefError('record-pattern appends to an existing ref-*.md card')
    data = copy.deepcopy(data)
    validate(project, data, snapshot=True)
    previous = load(project)
    if any(p['id'] == data['id'] for p in previous):
        raise DesignBriefError('pattern id exists; append a new id with supersedes to preserve history')
    if data.get('supersedes'):
        targets = [p for p in previous if p['id'] == data['supersedes'] and not p['_superseded']]
        if not targets:
            raise DesignBriefError('supersedes must name a current recorded pattern')
    text = path.read_text(encoding='utf-8')
    block = '\n\n## Reuse %s\n\n```design-pattern\n%s\n```\n' % (data['id'], json.dumps(data, indent=2, ensure_ascii=False))
    path.write_text(text.rstrip() + block, encoding='utf-8')
    return '%s recorded in %s; hashes freeze evidence, not taste approval' % (data['id'], card)


def terms(text: str) -> set[str]:
    return {w.rstrip('s') for w in re.findall(r'[a-z0-9][a-z0-9-]+', text.lower()) if w not in STOP}


def retrieve(project: Project, task: str, limit: int = 3) -> list[dict]:
    if limit < 1 or limit > 12:
        raise DesignBriefError('reference limit must be between 1 and 12')
    query = terms(task)
    ranked = []
    for data in load(project):
        if data['_superseded'] or data['status'] == 'retired':
            continue
        problem = terms(data['problem'] + ' ' + ' '.join(data['tags']))
        rest = terms(data['applies'] + ' ' + ' '.join(data['consumers']))
        score = 4 * len(query & problem) + len(query & rest)
        if score:
            data['_issues'] = issues(project, data)
            ranked.append((score, data))
    ranked.sort(key=lambda pair: (-pair[0], bool(pair[1]['_issues']), pair[1]['status'] != 'approved', pair[1]['id']))
    selected = [p for _, p in ranked[:limit]]
    # A relevant rejection remains visible even when approved examples fill the pack.
    rejection = next((p for _, p in ranked if p['status'] == 'rejected'), None)
    if rejection and rejection not in selected:
        selected.append(rejection)
    return selected


def describe(data: dict) -> list[str]:
    label = data['status'].upper() + (' / REVALIDATE' if data['_issues'] else '')
    lines = ['%s [%s] %s:%s' % (data['id'], label, data['_card'], data['_line']),
             'Problem: ' + data['problem'], 'Reuse: ' + data['relationship'],
             'Scope: ' + data['scope'], 'Applies: ' + data['applies'], 'Avoid: ' + data['avoid'],
             'Basis: ' + data['rationale'], 'Decision: ' + (data.get('decision') or 'none; inferred candidate'),
             'Implementation: ' + (', '.join(data['implementation']) or 'none; visual relationship only')]
    for image in data['evidence']:
        lines += ['Image (%s): %s' % (image['kind'], image['path']),
                  '  %s; %s; revision %s; scope: %s' % (image['state'], image['viewport'], image['revision'], image['scope']),
                  '  Recover: ' + image['recipe']]
    lines += ['Gap: ' + note for note in data['_issues']]
    return lines


def packet(project: Project, task: str, limit: int = 3, compact: bool = False) -> str:
    selected = retrieve(project, task, limit)
    out = ['Visual references for: ' + task]
    if not selected:
        return '\n'.join(out + ['No matching recorded patterns. This is a reference gap, not permission to invent approval.'])
    if not any(p['status'] == 'approved' and not p['_issues'] for p in selected):
        out.append('No current approved pattern in this pack; candidates, rejections and stale evidence are not fixed targets.')
    for data in selected:
        if compact:
            out += ['', describe(data)[0], '  Scope: ' + data['scope'],
                    '  Reuse: ' + data['relationship'], '  Avoid: ' + data['avoid']]
            out += ['  Image (%s): %s' % (image['kind'], image['path']) for image in data['evidence']]
            out += ['  Gap: ' + note for note in data['_issues']]
        else:
            out += [''] + describe(data)
    if compact:
        out += ['', 'Use `design-brief library "<problem>"` for implementation links, provenance and recovery recipes; --html writes the visual pack.']
    out += ['', 'Open the images. In the screen Record name reused patterns, intentional deviations, unresolved choices and comparison findings.']
    return '\n'.join(out)


def render_html(project: Project, task: str, limit: int = 3) -> str:
    esc = html.escape
    cards = []
    for data in retrieve(project, task, limit):
        images = []
        for image in data['evidence']:
            path = local(project, image['path'])
            if path.is_file() and digest(path.read_bytes()) == image['sha256']:
                mime = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}[path.suffix.lower()]
                src = 'data:%s;base64,%s' % (mime, base64.b64encode(path.read_bytes()).decode())
                images.append('<figure><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (src, esc(image['state']), esc(image['kind'] + ': ' + image['scope'])))
            else:
                images.append('<p>Image absent or changed; recover the frozen evidence before comparing.</p>')
        cards.append('<article><pre>%s</pre>%s</article>' % (esc('\n'.join(describe(data))), ''.join(images)))
    return ('<!doctype html><meta charset="utf-8"><title>Visual reference pack</title>'
            '<style>body{font:16px system-ui;margin:24px;background:#eee;color:#222}'
            'main{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:24px}'
            'article{background:white;padding:20px}pre{white-space:pre-wrap;overflow-wrap:anywhere}'
            'figure{margin:16px 0}img{width:100%%;height:auto}figcaption{font-weight:bold}</style>'
            '<h1>%s</h1><p>Scoped evidence, not a new approval. Open full-resolution images for visual judgment.</p>'
            '<main>%s</main>' % (esc(task), ''.join(cards) or '<p>No matching recorded patterns.</p>'))


def affected(project: Project, paths: list[str]) -> str:
    changed = {project.relative(local(project, p)) for p in paths}
    out = []
    for data in load(project):
        if data['_superseded'] or data['status'] == 'retired':
            continue
        tracked = set(data['dependencies']) | {e['path'] for e in data['evidence']}
        hits = tracked & changed
        if hits:
            out.append('%s: revalidate %s; changed: %s; consumers: %s' % (
                data['id'], data['_card'], ', '.join(sorted(hits)), ', '.join(data['consumers']) or 'none recorded'))
    return '\n'.join(out) or 'No recorded pattern dependencies matched.'


def health(project: Project) -> list[str]:
    return ['%s: %s; revalidate without rewriting the historical approval' % (p['id'], issue)
            for p in load(project) if not p['_superseded'] and p['status'] != 'retired'
            for issue in issues(project, p)]
