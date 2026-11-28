# -*- coding: utf-8 -*-
"""从說文原文提炼本义。规则：取第一句训释，去「也」尾，过滤脏数据。"""
import sqlite3, re, json, sys

DIRTY = ['大家都在查', '©', '同笔画', '说文解字同笔画', '說文解字同筆畫']
VOL = re.compile(r'^卷[一二三四五六七八九十百]+[上下]?\s*')

def extract(sw):
    """返回 (本义, 状态)"""
    if not sw: return None, 'empty'
    s = sw.strip()
    for d in DIRTY:
        if d in s: return None, 'dirty'
    s = VOL.sub('', s)
    first = s.split('。')[0].strip()
    if not first: return None, 'empty'
    if first == '闕' or first == '阙': return None, 'que'
    # 纯结构描述：「从X声」「从X从Y」无训释
    if re.fullmatch(r'从[^，。]{0,6}[聲声]?', first) and not first.endswith('也'):
        return None, 'structure'
    # 去「也」尾（保留「…也」中的语义）
    core = first
    if core.endswith('也') and len(core) > 1:
        core = core[:-1]
    # 超长：取第一个逗号前
    if len(core) > 25:
        core = core.split('，')[0].split(',')[0]
        if len(core) > 25:
            return None, 'toolong'
    if len(core) < 1 or len(core) > 25:
        return None, 'badlen'
    return core, 'ok'

if __name__ == '__main__':
    db = sqlite3.connect('data/ziyi.db'); c = db.cursor()
    rows = c.execute("SELECT ch,shuowen,benyi FROM hanzi WHERE shuowen IS NOT NULL AND shuowen!=''").fetchall()
    from collections import Counter
    stat = Counter(); out = []
    for ch, sw, by in rows:
        core, st = extract(sw)
        stat[st] += 1
        if st == 'ok' and not by:
            out.append((ch, core, sw))
    print("状态分布:", dict(stat))
    print("可补本义:", len(out))
    print("\n=== 抽样 40 ===")
    step = max(1, len(out)//40)
    for ch, core, sw in out[::step][:40]:
        print(f"  {ch} → {core}　　（原:{sw[:38]}）")
    json.dump([{'ch':a,'benyi':b,'shuowen':c} for a,b,c in out], open('out/benyi_from_shuowen.json','w'), ensure_ascii=False, indent=1)
    print("\n已写 out/benyi_from_shuowen.json")
