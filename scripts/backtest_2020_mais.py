import json, csv, os, sys
from datetime import date
from collections import defaultdict, Counter

BASE_JSON = "reports/base_operacional_2020.json"
BASE_CSV = "reports/base_operacional_2020.csv"
INICIO = date(2020, 1, 1)

def ler_base():
    if os.path.exists(BASE_JSON):
        with open(BASE_JSON, encoding="utf-8") as f:
            obj = json.load(f)
        if isinstance(obj, list):
            return obj, "JSON"
        if isinstance(obj, dict):
            for k in ("partidas", "matches", "jogos", "data"):
                if isinstance(obj.get(k), list):
                    return obj[k], "JSON"
    if os.path.exists(BASE_CSV):
        with open(BASE_CSV, encoding="utf-8-sig", newline="") as f:
            amostra = f.read(4096)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(amostra, delimiters=",;|\t")
            except csv.Error:
                dialect = csv.excel
            return list(csv.DictReader(f, dialect=dialect)), "CSV"
    raise FileNotFoundError("Base operacional 2020+ não encontrada.")

def numero(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None

def data_valida(v):
    try:
        return date.fromisoformat(str(v)[:10])
    except Exception:
        return None

def normalizar(r):
    d = data_valida(r.get("data") or r.get("date"))
    gm = numero(r.get("gols_mandante", r.get("home_score")))
    gv = numero(r.get("gols_visitante", r.get("away_score")))
    casa = r.get("mandante") or r.get("home_team") or r.get("home")
    fora = r.get("visitante") or r.get("away_team") or r.get("away")
    comp = r.get("competicao") or r.get("competition") or "Não informada"
    temporada = r.get("temporada") or r.get("season") or ""
    mid = r.get("match_id") or r.get("id") or ""
    return {
        "match_id": str(mid), "data": d.isoformat() if d else "",
        "competicao": str(comp), "temporada": str(temporada),
        "mandante": str(casa or ""), "visitante": str(fora or ""),
        "gols_mandante": gm, "gols_visitante": gv
    }

def media(total, n):
    return round(total / n, 3) if n else None

def salvar_csv(caminho, linhas, campos):
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(linhas)

try:
    bruta, formato = ler_base()
    jogos = [normalizar(r) for r in bruta]
    erros = []
    validos = []
    fora_do_corte = 0

    for i, j in enumerate(jogos, 1):
        d = data_valida(j["data"])
        if not d:
            erros.append(f"Registro {i}: data ausente ou inválida")
            continue
        if d < INICIO:
            fora_do_corte += 1
            continue
        if not j["mandante"] or not j["visitante"]:
            erros.append(f"Registro {i}: equipe ausente")
            continue
        if j["gols_mandante"] is None or j["gols_visitante"] is None:
            erros.append(f"Registro {i}: placar ausente ou inválido")
            continue
        if j["gols_mandante"] < 0 or j["gols_visitante"] < 0:
            erros.append(f"Registro {i}: placar negativo")
            continue
        validos.append(j)

    if not validos:
        raise ValueError("Nenhuma partida válida encontrada a partir de 01/01/2020.")

    validos.sort(key=lambda x: (x["data"], x["match_id"]))
    ids = [j["match_id"] for j in validos if j["match_id"]]
    duplicados = len(ids) - len(set(ids))

    partidas = []
    comp_stats = defaultdict(lambda: {
        "jogos": 0, "btts_sim": 0, "over15": 0, "over25": 0,
        "gols": 0, "mandante_gols": 0, "visitante_gols": 0
    })
    equipes = defaultdict(lambda: {
        "jogos": 0, "casa_jogos": 0, "fora_jogos": 0,
        "gm": 0, "gs": 0, "btts": 0, "vitorias": 0,
        "empates": 0, "derrotas": 0
    })
    total_gols = total_btts = total_o15 = total_o25 = 0
    gols_casa = gols_fora = 0

    for j in validos:
        a, b = j["gols_mandante"], j["gols_visitante"]
        soma = a + b
        btts = int(a > 0 and b > 0)
        o15, o25 = int(soma >= 2), int(soma >= 3)
        j.update({
            "total_gols": soma,
            "resultado_btts": "SIM" if btts else "NÃO",
            "over_15": "SIM" if o15 else "NÃO",
            "over_25": "SIM" if o25 else "NÃO",
            "resultado_1x2": "1" if a > b else ("X" if a == b else "2")
        })
        partidas.append(j)

        total_gols += soma
        gols_casa += a
        gols_fora += b
        total_btts += btts
        total_o15 += o15
        total_o25 += o25

        c = comp_stats[j["competicao"]]
        c["jogos"] += 1
        c["btts_sim"] += btts
        c["over15"] += o15
        c["over25"] += o25
        c["gols"] += soma
        c["mandante_gols"] += a
        c["visitante_gols"] += b

        casa, fora = j["mandante"], j["visitante"]
        ec, ef = equipes[casa], equipes[fora]
        ec["jogos"] += 1
        ec["casa_jogos"] += 1
        ec["gm"] += a
        ec["gs"] += b
        ec["btts"] += btts
        ef["jogos"] += 1
        ef["fora_jogos"] += 1
        ef["gm"] += b
        ef["gs"] += a
        ef["btts"] += btts

        if a > b:
            ec["vitorias"] += 1
            ef["derrotas"] += 1
        elif a == b:
            ec["empates"] += 1
            ef["empates"] += 1
        else:
            ef["vitorias"] += 1
            ec["derrotas"] += 1

    n = len(partidas)
    comp_linhas = []
    for nome, s in sorted(comp_stats.items()):
        comp_linhas.append({
            "competicao": nome, "jogos": s["jogos"],
            "btts_sim_pct": round(100*s["btts_sim"]/s["jogos"], 2),
            "btts_nao_pct": round(100*(s["jogos"]-s["btts_sim"])/s["jogos"], 2),
            "over15_pct": round(100*s["over15"]/s["jogos"], 2),
            "over25_pct": round(100*s["over25"]/s["jogos"], 2),
            "media_gols": media(s["gols"], s["jogos"]),
            "media_gols_mandante": media(s["mandante_gols"], s["jogos"]),
            "media_gols_visitante": media(s["visitante_gols"], s["jogos"])
        })

    equipe_linhas = []
    for nome, s in sorted(equipes.items()):
        equipe_linhas.append({
            "equipe": nome, "jogos": s["jogos"],
            "jogos_casa": s["casa_jogos"], "jogos_fora": s["fora_jogos"],
            "gm_media": media(s["gm"], s["jogos"]),
            "gs_media": media(s["gs"], s["jogos"]),
            "btts_pct": round(100*s["btts"]/s["jogos"], 2),
            "vitorias": s["vitorias"], "empates": s["empates"],
            "derrotas": s["derrotas"]
        })

    campos_partidas = [
        "match_id", "data", "competicao", "temporada", "mandante",
        "visitante", "gols_mandante", "gols_visitante", "total_gols",
        "resultado_btts", "over_15", "over_25", "resultado_1x2"
    ]
    salvar_csv("reports/backtest_partidas_2020.csv", partidas, campos_partidas)
    salvar_csv("reports/backtest_por_competicao_2020.csv", comp_linhas, list(comp_linhas[0]))
    salvar_csv("reports/backtest_por_equipe_2020.csv", equipe_linhas, list(equipe_linhas[0]))

    # Verifica se há arquivo de previsões individualizadas e pré-jogo.
    # Sem evidência temporal anterior ao jogo, não considera uma previsão válida.
    arquivos_candidatos = []
    for raiz, _, nomes in os.walk("reports"):
        for nome in nomes:
            p = os.path.join(raiz, nome)
            if nome.endswith((".csv", ".json")) and not nome.startswith("backtest_"):
                try:
                    with open(p, encoding="utf-8-sig") as f:
                        amostra = f.read(200000)
                    termos = ("previsao_btts", "previsão_btts", "prediction_btts",
                              "palpite_btts", "btts_predicted", "pre_match_prediction")
                    if any(t in amostra.lower() for t in termos):
                        arquivos_candidatos.append(p)
                except Exception:
                    pass

    resumo = {
        "status_integridade": "APROVADO" if not erros and duplicados == 0 else "APROVADO COM RESSALVAS",
        "tipo_relatorio": "ANÁLISE HISTÓRICA DESCRITIVA — NÃO É BACKTEST PREDITIVO",
        "fonte": formato,
        "data_corte": "2020-01-01",
        "total_registros_origem": len(bruta),
        "partidas_validas_2020_mais": n,
        "partidas_anteriores_ao_corte_ignoradas": fora_do_corte,
        "erros_de_validacao": erros,
        "ids_duplicados": duplicados,
        "periodo": {"inicio": partidas[0]["data"], "fim": partidas[-1]["data"]},
        "competicoes": len(comp_stats),
        "equipes": len(equipes),
        "indicadores": {
            "media_gols_por_jogo": media(total_gols, n),
            "media_gols_mandante": media(gols_casa, n),
            "media_gols_visitante": media(gols_fora, n),
            "btts_sim": total_btts,
            "btts_sim_pct": round(100*total_btts/n, 2),
            "btts_nao": n-total_btts,
            "btts_nao_pct": round(100*(n-total_btts)/n, 2),
            "over_15": total_o15,
            "over_15_pct": round(100*total_o15/n, 2),
            "over_25": total_o25,
            "over_25_pct": round(100*total_o25/n, 2)
        },
        "previsoes_pre_jogo": {
            "arquivos_com_indicios": arquivos_candidatos,
            "status": "NÃO VALIDADO: exige previsões por partida e registro temporal comprovando que foram feitas antes do início."
        },
        "limites_metodologicos": [
            "As frequências calculadas descrevem partidas já realizadas; não são previsões pré-jogo.",
            "Não foi atribuída assertividade nem ROI a palpites que não estejam preservados antes dos jogos.",
            "O protocolo oficial V3.0 não foi simulado: a base não contém todos os insumos necessários, como qualidade de chances, xG/xGA e contexto detalhado.",
            "GM e GS históricos não foram tratados como previsão para a própria partida.",
            "Nenhum xG ou xGA foi estimado ou inventado."
        ]
    }

    with open("reports/backtest_2020_mais.json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2)

    linhas_txt = [
        "RELATÓRIO BTTS — BASE 2020+",
        "="*55,
        f"Integridade: {resumo['status_integridade']}",
        f"Classificação: {resumo['tipo_relatorio']}",
        f"Período: {resumo['periodo']['inicio']} a {resumo['periodo']['fim']}",
        f"Partidas válidas: {n}",
        f"Competições: {len(comp_stats)} | Equipes: {len(equipes)}",
        f"Registros anteriores a 2020 ignorados: {fora_do_corte}",
        f"IDs duplicados: {duplicados}",
        "",
        "INDICADORES HISTÓRICOS",
        f"Média de gols por jogo: {resumo['indicadores']['media_gols_por_jogo']}",
        f"BTTS SIM: {total_btts} ({resumo['indicadores']['btts_sim_pct']}%)",
        f"BTTS NÃO: {n-total_btts} ({resumo['indicadores']['btts_nao_pct']}%)",
        f"Over 1.5: {total_o15} ({resumo['indicadores']['over_15_pct']}%)",
        f"Over 2.5: {total_o25} ({resumo['indicadores']['over_25_pct']}%)",
        "",
        "BACKTEST PREDITIVO",
        "NÃO EXECUTADO como teste de assertividade: é necessário localizar previsões",
        "individualizadas, preservadas antes do início de cada partida.",
        "",
        "PROTOCOLO V3.0",
        "Não foi declarado como testado. Faltam insumos completos para reproduzir",
        "fielmente seus pesos e critérios. Nenhum dado ausente foi inventado.",
        "",
        "ERROS DE VALIDAÇÃO"
    ]
    linhas_txt += [f"- {e}" for e in erros] if erros else ["Nenhum."]
    linhas_txt += ["", "LIMITES E OBSERVAÇÕES"] + [f"- {x}" for x in resumo["limites_metodologicos"]]
    with open("reports/backtest_2020_mais.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(linhas_txt) + "\n")

    with open("reports/auditoria_backtest_2020.json", "w", encoding="utf-8") as f:
        json.dump({
            "status": resumo["status_integridade"],
            "arquivos_gerados": [
                "reports/backtest_2020_mais.json",
                "reports/backtest_2020_mais.txt",
                "reports/backtest_partidas_2020.csv",
                "reports/backtest_por_competicao_2020.csv",
                "reports/backtest_por_equipe_2020.csv"
            ],
            "partidas": n, "erros": erros, "ids_duplicados": duplicados
        }, f, ensure_ascii=False, indent=2)

    print("\n===== RESULTADO DA EXECUÇÃO =====")
    print("Integridade:", resumo["status_integridade"])
    print("Partidas válidas 2020+:", n)
    print("Período:", resumo["periodo"]["inicio"], "até", resumo["periodo"]["fim"])
    print("Competições:", len(comp_stats), "| Equipes:", len(equipes))
    print("BTTS SIM:", resumo["indicadores"]["btts_sim_pct"], "%")
    print("BTTS NÃO:", resumo["indicadores"]["btts_nao_pct"], "%")
    print("Over 1.5:", resumo["indicadores"]["over_15_pct"], "%")
    print("Over 2.5:", resumo["indicadores"]["over_25_pct"], "%")
    print("IDs duplicados:", duplicados, "| Erros:", len(erros))
    print("Backtest preditivo: NÃO VALIDADO — sem comprovação de previsões pré-jogo.")
    print("Relatórios gerados em reports/")

except Exception as e:
    print("\nFALHA:", str(e))
    sys.exit(1)
