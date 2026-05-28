"""智能匹配引擎：CAS精匹配 → 品名模糊匹配 → 规格归一化"""
import re
import json
from thefuzz import fuzz

EN_TO_CN = {
    "sulfuric acid": "硫酸", "sulphuric acid": "硫酸",
    "hydrochloric acid": "盐酸", "nitric acid": "硝酸",
    "hydrofluoric acid": "氢氟酸", "methanol": "甲醇",
    "methyl alcohol": "甲醇", "acetone": "丙酮",
    "toluene": "甲苯", "hydrogen peroxide": "过氧化氢",
    "ammonia solution": "氨水", "ammonium hydroxide": "氨水",
    "potassium permanganate": "高锰酸钾", "sodium hydroxide": "氢氧化钠",
    "dichloromethane": "二氯甲烷", "methylene chloride": "二氯甲烷",
    "acetonitrile": "乙腈", "n-hexane": "正己烷", "hexane": "正己烷",
    "isopropanol": "异丙醇", "isopropyl alcohol": "异丙醇", "ipa": "异丙醇",
}


def normalize_name(name: str) -> str:
    lower = name.lower().strip()
    for en, cn in EN_TO_CN.items():
        if en in lower:
            name = cn
            break
    remove = [
        r'\bAR\b', r'\bHPLC\b', r'\bGR\b', r'\bCP\b',
        r'\b分析纯\b', r'\b优级纯\b', r'\b色谱纯\b', r'\b色谱级\b',
        r'\b化学纯\b', r'\b粒状\b', r'\bgrade\b', r'\bpellets\b',
        r'\bsolution\b', r'\bconcentrated\b', r'\d+%', r',\s*\d+%',
    ]
    for p in remove:
        name = re.sub(p, '', name, flags=re.IGNORECASE)
    name = re.sub(r'[（(][^)）]*[)）]', '', name)
    name = re.sub(r'[,;:]', ' ', name)
    return re.sub(r'\s+', ' ', name).strip().lower()


def extract_cas(text: str) -> list:
    return re.findall(r'\b\d{1,7}-\d{2}-\d\b', text)


def normalize_spec(spec: str) -> tuple:
    vol, wt, pack = None, None, None
    vm = re.search(r'(\d+)\s*(ml|mL|毫升|L|升|litre|liter)', spec, re.IGNORECASE)
    if vm:
        v = int(vm.group(1))
        vol = v * 1000 if vm.group(2).lower() in ('l', '升', 'litre', 'liter') else v
    wm = re.search(r'(\d+)\s*(g|克|kg|千克|gram)', spec, re.IGNORECASE)
    if wm:
        w = int(wm.group(1))
        wt = w * 1000 if wm.group(2).lower() in ('kg', '千克') else w
    pm = re.search(r'[\/每](瓶|桶|罐|袋|支|包|盒|bottle|drum)', spec, re.IGNORECASE)
    if pm:
        p = pm.group(1).lower()
        pack = {'bottle': '瓶', 'drum': '桶'}.get(p, p)
    return vol, wt, pack


def spec_similarity(spec_a: str, spec_b: str) -> float:
    vol_a, wt_a, pk_a = normalize_spec(spec_a)
    vol_b, wt_b, pk_b = normalize_spec(spec_b)
    score, count = 1.0, 0
    if pk_a and pk_b:
        count += 1
        if pk_a == pk_b:
            score += 0.3
    if vol_a and vol_b:
        count += 1
        if vol_a == vol_b:
            score += 0.7
        else:
            diff = abs(vol_a - vol_b) / max(vol_a, vol_b)
            score += 0.7 * (1 - diff)
    if wt_a and wt_b:
        count += 1
        if wt_a == wt_b:
            score += 0.7
    if count == 0:
        return 0.5
    return min(score / (1 + count), 1.0)


def match_external_to_catalog(raw_name: str, cas_hint: str, raw_spec: str, catalog: list) -> list:
    """catalog = [{'id': 1, 'name': '硫酸', 'cas_no': '7664-93-9', 'specification': 'AR 500ml/瓶'}]"""
    raw_name_norm = normalize_name(raw_name)
    raw_cas_list = extract_cas(raw_name)
    if cas_hint:
        raw_cas_list.append(cas_hint)

    results = []
    for m in catalog:
        score = 0.0
        method = ""

        if raw_cas_list and m.get("cas_no") and m["cas_no"] in raw_cas_list:
            score = 1.0
            method = "CAS精确匹配"
        else:
            cat_norm = normalize_name(m["name"])
            name_score = max(
                fuzz.token_sort_ratio(raw_name_norm, cat_norm),
                fuzz.partial_ratio(raw_name_norm, cat_norm),
                fuzz.ratio(raw_name_norm, cat_norm),
            ) / 100.0
            spec_score = spec_similarity(raw_spec, m["specification"])
            score = round(name_score * 0.6 + spec_score * 0.4, 3)
            method = f"品名匹配({name_score:.2f}) + 规格({spec_score:.2f})"

        if score >= 0.5:
            results.append({
                "material_id": m["id"],
                "material_name": m["name"],
                "score": score,
                "method": method,
                "specification": m["specification"],
            })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results
