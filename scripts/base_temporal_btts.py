import json, csv, os, hashlib
from collections import defaultdict
from datetime import datetime
from statistics import mean

SOURCE = "reports/base_operacional_2020.json"
OUTPUT = "data/base_temporal_btts_2020.jsonl"
CSV_OUT = "reports/base_temporal_btts_2020.csv"
JSON_OUT = "reports/auditoria_base_temporal_2020.json"
TXT_OUT = "reports/auditoria_base_temporal_2020.txt"

def load_matches():
    if not os.path.exists(SOURCE):
        raise FileNotFoundError("Base operacional 2020+ não encontrada.")
    with open(SOURCE, encoding="utf-8") as f:
        obj = json.load(f)
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for k in ("partidas", "matches", "jogos", "data"):
            if isinstance(obj.get(k), list):
                return obj[k]
    raise ValueError("Formato da base original não reconhecido.")

def normalize(raw):
    d = str(raw.get("data", raw.get("date", "")))[:10]
    datetime.strptime(d, "%Y-%m-%d")
    home = str(raw.get("mandante", raw.get("home_team", ""))).strip()
    away = str(raw.get("visitante", raw.get("away_team", ""))).strip()
    hg = int(raw.get("gols_mandante", raw.get("home_score")))
    ag = int(raw.get("gols_visitante", raw.get("away_score")))
    if not home or not away or hg < 0 or ag < 0:
        raise ValueError("Equipe ou placar inválido.")
    mid = str(raw.get("match_id", raw.get("id", ""))).strip()
    if not mid:
        mid = hashlib.sha256(
            f"{d}|{home}|{away}|{hg}|{ag}".encode()
        ).hexdigest()[:20]
    return {
        "match_id": mid, "data": d,
        "competicao": raw.get("competicao", raw.get("competition", "")),
        "temporada": raw.get("temporada", raw.get("season", "")),
        "mandante": home, "visitante": away,
        "gols_mandante": hg, "gols_visitante": ag,
        "btts_real": "SIM" if hg > 0 and ag > 0 else "NÃO",
        "over15_real": "SIM" if hg + ag >= 2 else "NÃO",
        "over25_real": "SIM" if hg + ag >= 3 else "NÃO",
        "resultado_1x2_real": "1" if hg > ag else ("X" if hg == ag else "2")
    }

def summarize(history, team, venue=None):
    selected = [
        x for x in history
        if (x["mandante"] == team or x["visitante"] == team)
        and (venue is None or
             (venue == "CASA" and x["mandante"] == team) or
             (venue == "FORA" and x["visitante"] == team))
    ]
    gf, ga = [], []
    for x in selected:
        if x["mandante"] == team:
            gf.append(x["gols_mandante"])
            ga.append(x["gols_visitante"])
        else:
            gf.append(x["gols_visitante"])
            ga.append(x["gols_mandante"])
    last = selected[-5:]
    lgf, lga = [], []
    for x in last:
        if x["mandante"] == team:
            lgf.append(x["gols_mandante"])
            lga.append(x["gols_visitante"])
        else:
            lgf.append(x["gols_visitante"])
            lga.append(x["gols_mandante"])
    return {
        "jogos_anteriores": len(selected),
        "gm_media_historica": round(mean(gf), 3) if gf else None,
        "gs_media_historica": round(mean(ga), 3) if ga else None,
        "gm_media_ultimos5": round(mean(lgf), 3) if lgf else None,
        "gs_media_ultimos5": round(mean(lga), 3) if lga else None,
        "jogos_ultimos5": len(last)
    }

def main():
    raw = load_matches()
    normalized, errors = [], []
    for i, r in enumerate(raw, 1):
        try:
            normalized.append(normalize(r))
        except Exception as e:
            errors.append({"registro": i, "erro": str(e)})

    normalized.sort(key=lambda x: (x["data"], x["match_id"]))
    ids = [x["match_id"] for x in normalized]
    duplicates = len(ids) - len(set(ids))
    if duplicates:
        raise ValueError(f"Foram encontrados {duplicates} IDs duplicados. Corrija antes de gerar a base temporal.")

    team_history = defaultdict(list)
    output = []

    # Regra conservadora: só utiliza jogos de datas estritamente anteriores.
    # Jogos da mesma data não entram, pois não há garantia de ordem dos horários.
    for match in normalized:
        home, away, day = match["mandante"], match["visitante"], match["data"]
        hhist = [x for x in team_history[home] if x["data"] < day]
        ahist = [x for x in team_history[away] if x["data"] < day]

        features = {
            "match_id": match["match_id"],
            "data": day,
            "competicao": match["competicao"],
            "temporada": match["temporada"],
            "mandante": home,
            "visitante": away,
            "gols_mandante": match["gols_mandante"],
            "gols_visitante": match["gols_visitante"],
            "btts_real": match["btts_real"],
            "over15_real": match["over15_real"],
            "over25_real": match["over25_real"],
            "resultado_1x2_real": match["resultado_1x2_real"],
            "historico_mandante": summarize(hhist, home),
            "historico_mandante_casa": summarize(hhist, home, "CASA"),
            "historico_visitante": summarize(ahist, away),
            "historico_visitante_fora": summarize(ahist, away, "FORA"),
            "regra_temporal": "Somente partidas com data estritamente anterior"
        }
        output.append(features)

        # Só adiciona o jogo ao histórico depois de construir suas próprias features.
        team_history[home].append(match)
        team_history[away].append(match)

    os.makedirs("data", exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        for r in output:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    flat = []
    for r in output:
        row = {
            "match_id": r["match_id"], "data": r["data"],
            "competicao": r["competicao"],
            "mandante": r["mandante"], "visitante": r["visitante"],
            "gols_mandante": r["gols_mandante"],
            "gols_visitante": r["gols_visitante"],
            "btts_real": r["btts_real"],
            "over15_real": r["over15_real"],
            "over25_real": r["over25_real"],
            "resultado_1x2_real": r["resultado_1x2_real"]
        }
        for prefix in ("historico_mandante", "historico_mandante_casa",
                       "historico_visitante", "historico_visitante_fora"):
            for k, v in r[prefix].items():
                row[prefix + "_" + k] = v
        flat.append(row)

    with open(CSV_OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(flat[0]) if flat else [])
        w.writeheader()
        w.writerows(flat)

    report = {
        "projeto": "BTTS CONTRA O MERCADO",
        "partidas_origem": len(raw),
        "partidas_processadas": len(output),
        "registros_com_erro": len(errors),
        "ids_duplicados": duplicates,
        "periodo": {
            "inicio": output[0]["data"] if output else None,
            "fim": output[-1]["data"] if output else None
        },
        "metodo_temporal": "Para cada jogo, somente partidas com data anterior são usadas nas features.",
        "partidas_mesma_data_excluidas_do_historico": True,
        "xg_disponivel": False,
        "previsoes_geradas": False,
        "status": "APROVADO" if output and not errors and not duplicates else "COM RESSALVAS",
        "erros": errors[:100],
        "arquivos": [OUTPUT, CSV_OUT]
    }
    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    with open(TXT_OUT, "w", encoding="utf-8") as f:
        f.write("AUDITORIA DA BASE TEMPORAL BTTS 2020+\n")
        f.write("=" * 55 + "\n")
        for k, v in report.items():
            f.write(f"{k}: {v}\n")

    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
