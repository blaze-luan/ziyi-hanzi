# -*- coding: utf-8 -*-
"""教育部《重編國語辭典修訂本》（萌典镜像）→ hanzi.mod_def
改进：多音字按义项数排序取主读音；清洗例句引文；控制字节预算。"""
import json, re, sqlite3

MAX_SENSE = 8          # 最多义项
MAX_DEF   = 80         # 单义项字数
MAX_BYTES = 900        # 单字总字节预算
BR = re.compile(r'\{?\[([0-9a-fA-F]{4,6})\]\}?')
clean_ch = lambda t: BR.sub(lambda m: chr(int(m.group(1), 16)), t or '')

POS_RANK = {'名':0,'動':1,'形':2,'副':3,'數':4,'量':5,'代':6,'介':7,'連':8,'助':9,'嘆':10,'感':11,'擬':12,'詞':13}

def clean_def(s):
    s = (s or '').strip()
    s = re.sub(r'《[^》]{1,40}》[：:].*$', '', s)      # 引文
    s = re.sub(r'如：「[^」]{0,50}」.*$', '', s)       # 例句
    s = re.sub(r'也稱為「[^」]{0,25}」。?', '', s)
    m = re.fullmatch(r'參見「([^」]{1,25})」條。?', s)
    if m:
        return '見「%s」' % m.group(1)
    s = s.strip('。 ')
    if len(s) > MAX_DEF:
        i = s.find('。')
        s = s[:i] if 0 < i <= MAX_DEF else s[:MAX_DEF]
    return s.strip('。 ')

def extract(e):
    hs = e.get('heteronyms', []) or []
    # 主读音 = 义项最多者；同分按原顺序
    order = sorted(range(len(hs)), key=lambda i: -len(hs[i].get('definitions', []) or []))
    senses = []
    for i in order:
        h = hs[i]; py = h.get('pinyin', '')
        ds = h.get('definitions', []) or []
        for df in ds:
            body = clean_def(df.get('def'))
            if not body:
                continue
            item = {'pos': (df.get('type') or '').strip(), 'def': body}
            if py: item['py'] = py
            ex = [x for x in (df.get('example') or []) if x][:1]
            if ex:
                e0 = re.sub(r'^如[：:]', '', ex[0]).strip()
                if len(e0) <= 60: item['ex'] = e0
            senses.append(item)
    # 去重 + 预算裁剪
    seen = set(); out = []
    for s in senses:
        k = s['def']
        if k in seen: continue
        seen.add(k); out.append(s)
    trimmed = []
    for s in out:
        trial = trimmed + [s]
        if len(trial) > MAX_SENSE: break
        if len(json.dumps(trial, ensure_ascii=False).encode()) > MAX_BYTES: break
        trimmed.append(s)
    return trimmed

def load_s2t(path):
    m = {}
    for line in open(path):
        if line.startswith('#') or not line.strip(): continue
        p = line.rstrip('\n').split('\t')
        if len(p) >= 2: m[p[0]] = p[1].split(' ')[0]
    return m

if __name__ == '__main__':
    d = json.load(open('/tmp/dict-revised.json'))
    idx = {}
    for e in d:
        t = clean_ch(e.get('title', ''))
        if len(t) == 1: idx[t] = e
    s2t = load_s2t('/tmp/STCharacters.txt')
    print(f"萌典单字 {len(idx)}｜简→繁 {len(s2t)}")

    db = sqlite3.connect('data/ziyi.db'); c = db.cursor()
    chars = [r[0] for r in c.execute("SELECT ch FROM hanzi").fetchall()]
    rows = []; stat = {'direct':0,'s2t':0,'miss':0,'empty':0}
    for ch in chars:
        e = idx.get(ch); src = 'moedict'
        if e is None:
            t = s2t.get(ch)
            if t and t in idx: e = idx[t]; src = 'moedict_s2t'
        if e is None: stat['miss'] += 1; continue
        senses = extract(e)
        if not senses: stat['empty'] += 1; continue
        stat['direct' if src=='moedict' else 's2t'] += 1
        rows.append((json.dumps(senses, ensure_ascii=False), src, ch))
    print("统计:", stat)
    c.execute("UPDATE hanzi SET mod_def=NULL, mod_def_src=NULL")
    c.executemany("UPDATE hanzi SET mod_def=?, mod_def_src=? WHERE ch=?", rows)
    db.commit()
    n = c.execute("SELECT COUNT(*) FROM hanzi WHERE mod_def IS NOT NULL AND mod_def!=''").fetchone()[0]
    print(f"写入 {len(rows)}｜覆盖 {n}/{len(chars)} = {n/len(chars)*100:.1f}%")
