import csv, json, os, re, sys
from collections import defaultdict
from datetime import datetime

BASE = "reports/base_completa_partidas.csv"
OUT = "reports"
os.makedirs(OUT, exist_ok=True)

def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        sample = f.read(10000)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,|\t")
            sep = dialect.delimiter
        except:
            sep = ";"
        reader = csv.DictReader(f, delimiter=sep)
        return list(reader), reader.fieldnames or []

def find_col(headers, aliases):
    mapped = {norm(h): h for h in headers}
    for alias in aliases:
        if norm(alias) in mapped:
            return mapped[norm(alias)]
    return None

def number(v):
    try:
        return int(float(str(v).replace(",", ".")))
    except:
        return None

if not os.path.isfile(BASE):
    sys.exit("ERRO: arquivo base_completa_partidas.csv não encontrado.")

rows, headers = read_csv(BASE)

cols = {
    "home": find_col(headers, ["mandante", "home_team", "home", "time_casa"]),
    "away": find_col(headers, ["visitante", "away_team", "away", "time_fora"]),
    "hg": find_col(headers, ["gols_mandante", "home_score", "home_goals", "gols_casa"]),
    "ag": find_col(headers, ["gols_visitante", "away_score", "away_goals", "gols_fora"]),
    "date": find_col(headers, ["data", "date", "match_date"]),
    "competition": find_col(headers, ["competicao", "competition", "competition_name"]),
    "season": find_col(headers, ["temporada", "season", "season_name"]),
    "match_id": find_col(headers, ["match_id", "id_partida"])
}

required = ["home", "away", "hg", "ag"]
missing = [x for x in required if not cols[x]]
if missing:
    print("CAMPOS ENCONTRADOS:", headers)
    sys.exit("ERRO: campos obrigatórios ausentes: " + ", ".join(missing))

matches = []
ignored = 0

for r in rows:
    home = str(r.get(cols["home"], "")).strip()
    away = str(r.get(cols["away"], "")).strip()
    hg = number(r.get(cols["hg"]))
    ag = number(r.get(cols["ag"]))
    if not home or not away or hg is None or ag is None or hg < 0 or ag < 0:
        ignored += 1
        continue
    matches.append({
        "id": r.get(cols["match_id"], ""),
        "date": r.get(cols["date"], "") if cols["date"] else "",
        "competition": r.get(cols["competition"], "") if cols["competition"] else "",
        "season": r.get(cols["season"], "") if cols["season"] else "",
        "home": home, "away": away, "hg": hg, "ag": ag
    })

if not matches:
    sys.exit("ERRO: nenhuma partida válida encontrada.")

def date_key(m):
    value = m["date"]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value[:10], fmt)
        except:
            pass
    return datetime.min

matches.sort(key=date_key)

stats = defaultdict(lambda: {
    "jogos": 0, "gm": 0, "gs": 0, "vitorias": 0,
    "empates": 0, "derrotas": 0, "btts_sim": 0,
    "over15": 0, "over25": 0
})
home_stats = defaultdict(lambda: {
    "jogos": 0, "gm": 0, "gs": 0, "vitorias": 0,
    "empates": 0, "derrotas": 0, "btts_sim": 0, "over15": 0
})
away_stats = defaultdict(lambda: {
    "jogos": 0, "gm": 0, "gs": 0, "vitorias": 0,
    "empates": 0, "derrotas": 0, "btts_sim": 0, "over15": 0
})
recent = defaultdict(list)
comp_stats = defaultdict(lambda: {
    "jogos": 0, "btts_sim": 0, "over15": 0, "gols": 0
})

for m in matches:
    h, a, hg, ag = m["home"], m["away"], m["hg"], m["ag"]
    btts = int(hg > 0 and ag > 0)
    over15 = int(hg + ag >= 2)
    over25 = int(hg + ag >= 3)

    for team, gf, ga in [(h, hg, ag), (a, ag, hg)]:
        s = stats[team]
        s["jogos"] += 1
        s["gm"] += gf
        s["gs"] += ga
        s["btts_sim"] += btts
        s["over15"] += over15
        s["over25"] += over25
        s["vitorias"] += int(gf > ga)
        s["empates"] += int(gf == ga)
        s["derrotas"] += int(gf < ga)
        recent[team].append({
            "data": m["date"], "adversario": a if team == h else h,
            "gols_pro": gf, "gols_contra": ga,
            "btts": bool(btts), "over15": bool(over15)
        })

    for team, gf, ga in [(h, hg, ag), (a, ag, hg)]:
        target = home_stats[team] if team == h else away_stats[team]
        target["jogos"] += 1
        target["gm"] += gf
        target["gs"] += ga
        target["vitorias"] += int(gf > ga)
        target["empates"] += int(gf == ga)
        target["derrotas"] += int(gf < ga)
        target["btts_sim"] += btts
        target["over15"] += over15

    key = (m["competition"], m["season"])
    c = comp_stats[key]
    c["jogos"] += 1
    c["btts_sim"] += btts
    c["over15"] += over15
    c["gols"] += hg + ag

def pct(n, d):
    return round(100 * n / d, 2) if d else 0

def finalize(source):
    result = {}
    for team, s in source.items():
        j = s["jogos"]
        result[team] = {
            **s,
            "media_gols_marcados": round(s["gm"] / j, 3) if j else 0,
            "media_gols_sofridos": round(s["gs"] / j, 3) if j else 0,
            "taxa_btts_sim": pct(s["btts_sim"], j),
            "taxa_btts_nao": pct(j - s["btts_sim"], j),
            "taxa_over15": pct(s["over15"], j),
            "taxa_vitorias": pct(s["vitorias"], j)
        }
    return result

gerais = finalize(stats)
casa = finalize(home_stats)
fora = finalize(away_stats)

form = []
for team, games in recent.items():
    last = games[-5:]
    form.append({
        "equipe": team,
        "jogos_considerados": len(last),
        "ultimos_jogos": last[::-1],
        "gm_ultimos5": sum(x["gols_pro"] for x in last),
        "gs_ultimos5": sum(x["gols_contra"] for x in last),
        "media_gm_ultimos5": round(sum(x["gols_pro"] for x in last) / len(last), 3),
        "media_gs_ultimos5": round(sum(x["gols_contra"] for x in last) / len(last), 3),
        "btts_sim_ultimos5": sum(x["btts"] for x in last),
        "over15_ultimos5": sum(x["over15"] for x in last)
    })

competitions = []
for (competition, season), s in sorted(comp_stats.items()):
    j = s["jogos"]
    competitions.append({
        "competicao": competition, "temporada": season,
        **s,
        "taxa_btts_sim": pct(s["btts_sim"], j),
        "taxa_btts_nao": pct(j - s["btts_sim"], j),
        "taxa_over15": pct(s["over15"], j),
        "media_gols": round(s["gols"] / j, 3) if j else 0
    })

def save_csv(path, data):
    if not data:
        return
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0].keys()), delimiter=";")
        writer.writeheader()
        writer.writerows(data)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

save_json(OUT + "/motor_btts_equipes.json", gerais)
save_json(OUT + "/motor_btts_casa.json", casa)
save_json(OUT + "/motor_btts_fora.json", fora)
save_json(OUT + "/motor_btts_forma_ultimos5.json", form)
save_json(OUT + "/motor_btts_competicoes.json", competitions)

save_csv(OUT + "/motor_btts_equipes.csv", [
    {"equipe": k, **v} for k, v in sorted(gerais.items())
])
save_csv(OUT + "/motor_btts_casa.csv", [
    {"equipe": k, **v} for k, v in sorted(casa.items())
])
save_csv(OUT + "/motor_btts_fora.csv", [
    {"equipe": k, **v} for k, v in sorted(fora.items())
])
save_csv(OUT + "/motor_btts_forma_ultimos5.csv", form)
save_csv(OUT + "/motor_btts_competicoes.csv", competitions)

audit = {
    "partidas_lidas": len(rows),
    "partidas_validas": len(matches),
    "partidas_ignoradas": ignored,
    "equipes_identificadas": len(gerais),
    "competicao_temporada": len(competitions),
    "campos_utilizados": cols,
    "xg_disponivel": False,
    "observacao": "xG não foi calculado nem estimado. Indicadores derivados exclusivamente dos placares."
}
save_json(OUT + "/auditoria_motor_btts.json", audit)

print("\n===== MOTOR BTTS 1.0 CONCLUÍDO =====")
print(json.dumps(audit, ensure_ascii=False, indent=2))
print("\nARQUIVOS GERADOS:")
for f in sorted(os.listdir(OUT)):
    if f.startswith("motor_btts_") or f == "auditoria_motor_btts.json":
        print(f, os.path.getsize(os.path.join(OUT, f)), "bytes")
