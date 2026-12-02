"""Apriori and Eclat: independent implementations for educational comparison."""
from collections import Counter, defaultdict
from itertools import combinations
from math import ceil

def apriori(baskets, min_support=0.015, max_size=3):
    baskets = [frozenset(b) for b in baskets if b]
    n = len(baskets)
    if not n: return {}
    threshold = max(1, ceil(n * min_support))
    counts = Counter(x for b in baskets for x in b)
    level = {frozenset([x]): c for x,c in counts.items() if c >= threshold}
    found = dict(level)
    k = 2
    while level and k <= max_size:
        prev = set(level)
        candidates = set()
        for a,b in combinations(sorted(prev, key=lambda s: tuple(sorted(s))), 2):
            union = a | b
            if len(union)==k and all(frozenset(t) in prev for t in combinations(union,k-1)):
                candidates.add(union)
        next_level = {c: sum(c <= basket for basket in baskets) for c in candidates}
        level = {c:v for c,v in next_level.items() if v>=threshold}
        found.update(level); k+=1
    return found

def eclat(baskets, min_support=0.015, max_size=3):
    baskets = [set(b) for b in baskets if b]
    n = len(baskets)
    if not n: return {}
    threshold = max(1,ceil(n*min_support))
    tidsets = defaultdict(set)
    for i,b in enumerate(baskets):
        for item in b: tidsets[item].add(i)
    items = sorted([(frozenset([k]),v) for k,v in tidsets.items() if len(v)>=threshold], key=lambda z: tuple(z[0]))
    result={}
    def dfs(prefix, tail):
        for i,(item,tids) in enumerate(tail):
            new = prefix | item
            result[new]=len(tids)
            if len(new)>=max_size: continue
            next_tail=[]
            for item2,tids2 in tail[i+1:]:
                common=tids & tids2
                if len(common)>=threshold: next_tail.append((item2,common))
            dfs(new,next_tail)
    dfs(frozenset(),items)
    return result

def rules_from_itemsets(itemsets, n_baskets, min_confidence=.25, min_lift=1.0):
    rules=[]
    for combo,count in itemsets.items():
        if len(combo)<2: continue
        for size in range(1,len(combo)):
            for lhs in combinations(sorted(combo),size):
                left=frozenset(lhs); right=combo-left
                if left not in itemsets or right not in itemsets: continue
                confidence=count/itemsets[left]
                lift=confidence/(itemsets[right]/n_baskets)
                if confidence>=min_confidence and lift>=min_lift:
                    rules.append({'antecedent':', '.join(sorted(left)), 'consequent':', '.join(sorted(right)),
                        'support':round(count/n_baskets,4),'confidence':round(confidence,4),'lift':round(lift,4),
                        'count':count, 'left':sorted(left), 'right':sorted(right)})
    return sorted(rules,key=lambda r:(-r['lift'],-r['confidence'],-r['count']))
