"""Reads Aerofly .tmd files (plain text, one property per line; objects at 12 spaces, their properties at 16, nested ones deeper)."""
import re

def read(fn):
    """list of objects: dict(section, cls, name, props=[(depth, type, property, value)])"""
    t = re.sub(r'//.*', '', open(fn, encoding='utf-8-sig', errors='replace').read()).expandtabs(4)
    out = []; section = ''; cur = None
    for l in t.splitlines():
        m = re.match(r'^ {8}<\[pointer_list_\w+\]\s*\[(\w+)\]', l)
        if m: section = m[1]; cur = None; continue
        m = re.match(r'^ {12}<\[(\w+)\]\s*\[(\w*)\]', l)
        if m: cur = dict(section=section, cls=m[1], name=m[2], props=[]); out.append(cur); continue
        m = re.match(r'^( {13,})<\[(\w+)\]\s*\[(\w+)\]\s*(?:\[(.*)\]\s*>)?', l)
        if m and cur: cur['props'].append((len(m[1]), m[2], m[3], (m[4] or '').strip()))
    return out

TEXT = ('SoundFile', 'Tags', 'Qualifiers', 'Text', 'TextureName')      # properties whose value is text, not a reference

def refs(obj):
    """references of an object: (property, target object, target output)"""
    for _, _, p, v in obj['props']:
        if p in TEXT or p.startswith('Message') or obj['cls'] == 'constant_text': continue
        for o, q in re.findall(r'\b([A-Za-z]\w*)\.([A-Za-z]\w*)', v): yield p, o, q
