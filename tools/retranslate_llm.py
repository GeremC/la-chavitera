#!/usr/bin/env python3
"""
Essai : retraduit des recettes ENTIÈRES (titre, étapes, description) avec un modèle local Ollama.

N'écrit que son fichier de sortie, au format de translations_fr.json ({id:{n,st,desc}}).
Une recette qui échoue deux fois aux contrôles est absente de la sortie : l'ancienne traduction reste.
Relancer reprend là où on s'était arrêté. Les recettes les mieux classées passent d'abord.

    python3 tools/retranslate_llm.py --model gemma4:12b --limit 3000
    python3 tools/retranslate_llm.py --selftest
"""
import argparse, html, json, os, re, subprocess, sys, threading, time, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT.parent / "la-chavitera-captures" / "traductions"
EN_REV = "a5bf2bc"  # dernier commit où data/ est encore en anglais (descriptions d'origine)

SYSTEM = """Tu es traducteur culinaire. Traduis en français la recette donnée en JSON.
- Français de cuisine naturel, comme dans un livre de recettes français ; jamais de mot à mot.
- Toutes les consignes à l'infinitif (Ajouter, Mélanger, Servir), jamais à l'impératif.
- Titre appétissant et naturel, noms propres et marques gardés (Olive Garden, Kittencal), sans point final.
- Chaque étape source donne exactement une étape traduite, dans le même ordre.
- Nombres, quantités, durées et températures recopiés tels quels, en chiffres, avec les unités de la source (aucune conversion).
- OBLIGATOIRE : dans les étapes, nommer chaque ingrédient EXACTEMENT par son nom "fr" de la liste "ingredients" (au singulier ou au pluriel), même si un autre mot te paraît meilleur. Ne pas le remplacer par un synonyme ni par un pronom.
- Si un nom "fr" de la liste est une mauvaise traduction de son "en", l'utiliser quand même et le signaler dans noms_faux ("nom fr -> meilleur nom"). Sinon noms_faux est vide.
- stock/broth = bouillon ; ground meat = viande hachée ; scalloped potatoes = gratin de pommes de terre.
- Aucune entité HTML. Ne rien ajouter ni retirer.
Réponds avec : titre, etapes, noms_faux, description (chaîne vide si la source n'en a pas)."""

FRAC = {"½": "1/2", "¼": "1/4", "¾": "3/4", "⅓": "1/3", "⅔": "2/3", "⅛": "1/8"}
HALF_EN = re.compile(r"\b(?:half|halves|halved|halve|demi)", re.I)
HALF_FR = re.compile(r"\b(?:moitié|demie?s?)\b", re.I)
ENTITY = re.compile(r"&(?:#\d+|#x[0-9a-fA-F]+|[a-zA-Z]+);")


def clean(s):
    return html.unescape(html.unescape(s or "")).strip()


def numbers(text):
    for k, v in FRAC.items():
        text = text.replace(k, " " + v)
    text = re.sub(r"(?<=\d)[,  ](?=\d{3}\b)", "", text)  # 1,000 / 1 000
    # zéros de tête retirés : la date 3/07 devient 07/03
    return Counter(re.sub(r"^0+(?=\d)", "", n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", text))


def lost_numbers(en, fr):
    """Nombres de la source absents de la traduction ; « 1/2 » peut s'écrire « moitié » ou « demi »."""
    lost = numbers(en) - numbers(fr)
    # seuls les « demi » français en plus des « half » anglais comptent
    spare = len(HALF_FR.findall(fr)) - len(HALF_EN.findall(en))
    halves = len(re.findall(r"(?<![\d/])1/2(?![\d/])|½", en))
    for _ in range(max(0, min(spare, halves))):
        if lost["1"] and lost["2"]:
            lost -= Counter(["1", "2"])
    return lost


def check(src, out):
    """Liste des défauts d'une traduction (vide = acceptée)."""
    st = out.get("etapes")
    if not isinstance(st, list) or len(st) != len(src["etapes"]):
        return ["nombre d'étapes"]
    bad = []
    texts = [out.get("titre"), *st] + ([out.get("description")] if src["description"] else [])
    if not all(isinstance(t, str) and t.strip() for t in texts):
        return ["texte vide"]
    if any(ENTITY.search(t) for t in texts):
        bad.append("entité HTML")
    # étape par étape : un nombre perdu ne doit pas être compensé ailleurs
    pairs = [(src["titre"], out["titre"]), *zip(src["etapes"], st)]
    if src["description"]:
        pairs.append((src["description"], out["description"]))
    lost = Counter()
    for a, b in pairs:
        lost += lost_numbers(a, b)
    if lost:
        bad.append("nombres perdus : " + " ".join(lost))
    return bad


def forms(name):
    """Singulier et pluriel d'un nom (mêmes règles que variants() de js/steps.js)."""
    s = re.sub(r"\(.*?\)", "", (name or "").lower()).strip()
    if len(s) < 3:
        return set()
    v = {s}
    if s.endswith("ies"):
        v.add(s[:-3] + "y")
    elif s.endswith("oes"):
        v.add(s[:-2])
    elif s.endswith("s"):
        v.add(s[:-1])
    else:
        v.add(s + "s")
    return v


GENERIC = set("sauce oil powder juice extract paste leaves leaf seeds seed flakes mix water fresh dried ground large small "
              "whole sliced chopped cream stock broth de du la le en frais moulu séché poudre jus huile".split())


def cited(names, text):
    terms = set()
    for full, word in names:
        terms |= forms(full)
        if len(word) >= 4 and word not in GENERIC:
            terms |= forms(word)
    return any(re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", text) for t in terms)


def missing(src, steps):
    """Noms français d'ingrédients cités par les étapes anglaises mais jamais par les françaises."""
    en_text, fr_text = " ".join(src["etapes"]).lower(), " ".join(steps).lower()
    out = []
    for n, k, fr in src["_noms"]:
        en = [(x, (x.lower().split() or [""])[-1]) for x in (n, k) if x]
        if fr and cited(en, en_text) and not cited([(fr, fr.lower().split()[0])], fr_text):
            out.append(fr)
    return out


def load_recipes():
    index = json.loads((ROOT / "data/index.json").read_text("utf-8"))["recipes"]
    details, en_desc = {}, {}
    for f in (ROOT / "data/r").glob("*.json"):
        details.update(json.loads(f.read_text("utf-8")))
        old = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{EN_REV}:data/r/{f.name}"])
        en_desc.update({k: d.get("desc") for k, d in json.loads(old).items()})
    out = {}
    for r in sorted(index, key=lambda r: -r["s"]):
        rid = str(r["id"])
        d = details.get(rid)
        if d:
            out[rid] = {"titre": clean(r["n"]),
                        "ingredients": [{"en": clean(e.get("raw") or e["n"]), "fr": e.get("fr", "")} for e in d["ing"]],
                        "etapes": [clean(s) for s in d.get("stEn") or d["st"]],
                        "description": clean(en_desc.get(rid))[:600],
                        "_noms": [(e["n"], e.get("k"), e.get("fr", "")) for e in d["ing"]]}
    return out


def ask(url, model, src, attempt, note="", ctx=8192):
    n = len(src["etapes"])
    schema = {"type": "object", "required": ["titre", "etapes", "noms_faux", "description"], "properties": {
        "titre": {"type": "string"},
        "etapes": {"type": "array", "items": {"type": "string"}, "minItems": n, "maxItems": n},
        "noms_faux": {"type": "array", "items": {"type": "string"}},
        "description": {"type": "string"}}}
    body = {"model": model, "stream": False, "think": False, "format": schema, "keep_alive": "5m",
            "options": {"temperature": 0.2 + 0.3 * attempt, "seed": attempt, "num_ctx": ctx, "num_predict": 4096},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": json.dumps({k: v for k, v in src.items() if k[0] != "_"}, ensure_ascii=False) + note}]}
    req = urllib.request.Request(url + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        res = json.load(r)
    return res


def translate(url, model, src, ctx=8192):
    """(traduction ou None, statistiques). Une panne réseau/serveur remonte : relancer reprendra.

    Un ingrédient non cité provoque un nouvel essai mais ne rejette pas : on garde le meilleur et on le signale."""
    t0, fails, tokens, best, note = time.time(), [], 0, None, ""
    for attempt in (0, 1):
        res = ask(url, model, src, attempt, note, ctx)
        tokens += res.get("eval_count", 0)
        try:
            out = json.loads(res["message"]["content"])
            bad = check(src, out)
        except (ValueError, KeyError, AttributeError):
            bad = ["JSON illisible"]
        if bad:
            fails.append(bad)
            note = "\nAttention, traduire chaque étape EN ENTIER. Essai précédent refusé : " + " ; ".join(bad)
            continue
        absent = missing(src, out["etapes"])
        if best is None or len(absent) < len(best[1]):
            best = out, absent
        if not absent:
            break
        fails.append(["ingrédients non cités : " + ", ".join(absent)])
        note = "\nAttention, citer par leur nom exact dans les étapes : " + ", ".join(absent)
    stats = {"s": round(time.time() - t0, 1), "tokens": tokens, "echecs": fails}
    if best is None:
        return None, stats
    out, stats["absents"] = best
    stats["noms_faux"] = out.get("noms_faux", [])
    tr = {"n": out["titre"].strip().rstrip("."), "st": [s.strip() for s in out["etapes"]]}
    if src["description"]:
        tr["desc"] = out["description"].strip()
    return tr, stats


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf-8")
    os.replace(tmp, path)


def selftest():
    src = {"titre": "Pie", "etapes": ["Bake 1 1/2 hours at 350°F.", "Add 1,000 g."], "description": ""}
    ok = {"titre": "Tarte", "etapes": ["Cuire 1 ½ heure à 350°F.", "Ajouter 1000 g."], "description": ""}
    assert check(src, ok) == []
    assert check(src, {**ok, "etapes": ok["etapes"][:1]}) == ["nombre d'étapes"]
    assert check(src, {**ok, "etapes": ["Cuire à 180 °C.", "Ajouter 1000 g."]})[0].startswith("nombres")
    assert check(src, {**ok, "titre": "Tarte &amp; co"}) == ["entité HTML"]
    assert check(src, {**ok, "titre": " "}) == ["texte vide"]
    for en, fr in (("Use 1/2 of the mix.", "Utiliser la moitié."), ("A day and a 1/2.", "Un jour et demi."),
                   ("Updated 7/25/11 and 3/07.", "Mis à jour le 25/07/11 et le 07/03.")):
        assert not lost_numbers(en, fr), en
    for en, fr in (("Add 1/2 cup water.", "Ajouter l'eau."), ("Cut in half, add 1/2 cup.", "Couper en deux moitiés."),
                   ("Cut in half, add 1/2 cup.", "Couper en deux, ajouter. Moitié."), ("Add 1 1/2 cups.", "Ajouter 1 tasse."),
                   ("Bake at 350 for 25 min.", "Cuire à 180 pendant 25 min."), ("Bake 45 to 60 min.", "Cuire 45 min.")):
        assert lost_numbers(en, fr), en
    ing = {"etapes": ["Add the kale."], "_noms": [("fresh kale", "kale", "blette")]}
    assert missing(ing, ["Ajouter le chou."]) == ["blette"]
    assert missing(ing, ["Ajouter les blettes."]) == []
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemma4:12b")
    ap.add_argument("--url", default="http://localhost:11434")
    ap.add_argument("--out", type=Path, help="fichier de sortie (défaut : captures/traductions/<modèle>.json)")
    ap.add_argument("--ids", help="liste d'id séparés par des virgules")
    ap.add_argument("--limit", type=int, default=0, help="les N mieux classées")
    ap.add_argument("--parallel", type=int, default=1)
    ap.add_argument("--ctx", type=int, default=8192, help="taille de contexte (4096 pour un gros modèle)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    path = a.out or OUT_DIR / (re.sub(r"\W+", "-", a.model) + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    done = json.loads(path.read_text("utf-8")) if path.exists() else {}
    recipes = load_recipes()
    ids = a.ids.split(",") if a.ids else list(recipes)[:a.limit or None]
    todo = [i for i in ids if i not in done]
    print(f"{len(todo)} recettes à traduire ({len(ids) - len(todo)} déjà faites) -> {path}", flush=True)
    stats_path = path.with_suffix(".stats.json")
    stats = json.loads(stats_path.read_text("utf-8")) if stats_path.exists() else {}
    lock, t0, last = threading.Lock(), time.time(), time.time()

    def one(rid):
        nonlocal last
        tr, st = translate(a.url, a.model, recipes[rid], a.ctx)
        with lock:
            stats[rid] = st
            if tr:
                done[rid] = tr
            print(f"  {rid} {st['s']} s {'OK' if tr else 'ÉCHEC'} {st['echecs'] or ''}", flush=True)
            if time.time() - last > 30:
                save(path, done); save(stats_path, stats); last = time.time()

    pool = ThreadPoolExecutor(a.parallel)
    try:
        list(pool.map(one, todo))
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
        save(path, done); save(stats_path, stats)
    print(f"{len(todo)} recettes en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    sys.exit(main())
