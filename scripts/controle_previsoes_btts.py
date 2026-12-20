#!/usr/bin/env python3
import argparse
import csv
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ARQUIVO = "data/previsoes_pre_jogo.jsonl"
BASE = "reports/base_operacional_2020.json"
RELATORIO_JSON = "reports/auditoria_previsoes_btts.json"
RELATORIO_CSV = "reports/auditoria_previsoes_btts.csv"
RELATORIO_TXT = "reports/auditoria_previsoes_btts.txt"
FUSO = ZoneInfo("America/Sao_Paulo")

def agora():
    return datetime.now(FUSO)

def interpretar_data(valor):
    try:
        d = datetime.fromisoformat(valor.replace("Z", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=FUSO)
        return d
    except Exception:
        raise ValueError("Data inválida. Use ISO: 2026-12-21T18:00:00-03:00")

def carregar_previsoes():
    registros = []
    if not os.path.exists(ARQUIVO):
        return registros
    with open(ARQUIVO, encoding="utf-8") as f:
        for numero, linha in enumerate(f, 1):
            if not linha.strip():
                continue
            try:
                registros.append(json.loads(linha))
            except json.JSONDecodeError:
                raise ValueError(f"JSON inválido no registro {numero} de {ARQUIVO}")
    return registros

def carregar_base():
    if not os.path.exists(BASE):
        raise FileNotFoundError(f"Base não encontrada: {BASE}")
    with open(BASE, encoding="utf-8") as f:
        obj = json.load(f)
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for chave in ("partidas", "matches", "jogos", "data"):
            if isinstance(obj.get(chave), list):
                return obj[chave]
    raise ValueError("Formato da base de partidas não reconhecido.")

def resultado_real(jogo):
    a = jogo.get("gols_mandante", jogo.get("home_score"))
    b = jogo.get("gols_visitante", jogo.get("away_score"))
    try:
        a, b = int(a), int(b)
    except (TypeError, ValueError):
        return None
    return {
        "btts": "SIM" if a > 0 and b > 0 else "NÃO",
        "over15": "SIM" if a + b >= 2 else "NÃO",
        "resultado_1x2": "1" if a > b else ("X" if a == b else "2"),
        "placar": f"{a}x{b}"
    }

def registrar(args):
    mid = str(args.match_id).strip()
    if not mid:
        raise ValueError("match_id não pode ficar vazio.")

    inicio = interpretar_data(args.inicio)
    momento = agora()

    if momento >= inicio:
        raise ValueError("BLOQUEADO: a partida já começou ou o horário de início já passou.")

    registros = carregar_previsoes()
    if any(str(r.get("match_id")) == mid for r in registros):
        raise ValueError("BLOQUEADO: já existe previsão registrada para este match_id. Não sobrescrevemos palpites.")

    btts = args.btts.upper()
    over = args.over15.upper()
    resultado = args.resultado.upper()

    if btts not in ("SIM", "NÃO"):
        raise ValueError("BTTS deve ser SIM ou NÃO.")
    if over not in ("SIM", "NÃO"):
        raise ValueError("Over 1.5 deve ser SIM ou NÃO.")
    if resultado not in ("1", "X", "2"):
        raise ValueError("Resultado deve ser 1, X ou 2.")

    registro = {
        "match_id": mid,
        "registrado_em": momento.isoformat(),
        "inicio_partida": inicio.isoformat(),
        "mandante": args.mandante.strip(),
        "visitante": args.visitante.strip(),
        "competicao": args.competicao.strip(),
        "previsao_btts": btts,
        "previsao_over15": over,
        "previsao_1x2": resultado,
        "percentual_btts": args.percentual_btts,
        "odd_btts": args.odd_btts,
        "odd_over15": args.odd_over15,
        "odd_1x2": args.odd_1x2,
        "versao_metodo": args.metodo,
        "observacao": args.observacao or ""
    }

    os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
    with open(ARQUIVO, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    print("PREVISÃO REGISTRADA.")
    print("ID:", mid)
    print("Registrada em:", registro["registrado_em"])
    print("Início:", registro["inicio_partida"])
    print("BTTS:", btts, "| Over 1.5:", over, "| 1X2:", resultado)
    print("Registro preservado. Não será sobrescrito.")

def auditar():
    previsoes = carregar_previsoes()
    jogos = carregar_base()
    mapa = {}
    for j in jogos:
        mid = j.get("match_id", j.get("id"))
        if mid is not None:
            mapa[str(mid)] = j

    linhas = []
    pendentes = []
    sem_correspondencia = []
    invalidas = []

    for p in previsoes:
        mid = str(p.get("match_id", ""))
        jogo = mapa.get(mid)
        if jogo is None:
            sem_correspondencia.append(mid)
            continue

        real = resultado_real(jogo)
        if real is None:
            pendentes.append(mid)
            continue

        try:
            registrado = interpretar_data(p["registrado_em"])
            inicio = interpretar_data(p["inicio_partida"])
            data_jogo = interpretar_data(str(jogo.get("data", "")) + "T23:59:00-03:00")
            if registrado >= inicio:
                invalidas.append(mid)
                continue
        except Exception:
            invalidas.append(mid)
            continue

        linhas.append({
            "match_id": mid,
            "data": jogo.get("data", ""),
            "mandante": p.get("mandante", jogo.get("mandante", "")),
            "visitante": p.get("visitante", jogo.get("visitante", "")),
            "placar": real["placar"],
            "previsao_btts": p.get("previsao_btts", ""),
            "real_btts": real["btts"],
            "acerto_btts": "SIM" if p.get("previsao_btts") == real["btts"] else "NÃO",
            "previsao_over15": p.get("previsao_over15", ""),
            "real_over15": real["over15"],
            "acerto_over15": "SIM" if p.get("previsao_over15") == real["over15"] else "NÃO",
            "previsao_1x2": p.get("previsao_1x2", ""),
            "real_1x2": real["resultado_1x2"],
            "acerto_1x2": "SIM" if p.get("previsao_1x2") == real["resultado_1x2"] else "NÃO",
            "registrado_em": p.get("registrado_em", ""),
            "inicio_partida": p.get("inicio_partida", "")
        })

    total = len(linhas)
    resumo = {}
    for mercado, campo in (
        ("BTTS", "acerto_btts"),
        ("OVER_1_5", "acerto_over15"),
        ("RESULTADO_1X2", "acerto_1x2")
    ):
        acertos = sum(1 for x in linhas if x[campo] == "SIM")
        erros = total - acertos
        resumo[mercado] = {
            "partidas_auditadas": total,
            "acertos": acertos,
            "erros": erros,
            "assertividade_pct": round(100 * acertos / total, 2) if total else None
        }

    os.makedirs("reports", exist_ok=True)
    campos = list(linhas[0]) if linhas else [
        "match_id", "data", "mandante", "visitante", "placar",
        "previsao_btts", "real_btts", "acerto_btts",
        "previsao_over15", "real_over15", "acerto_over15",
        "previsao_1x2", "real_1x2", "acerto_1x2",
        "registrado_em", "inicio_partida"
    ]
    with open(RELATORIO_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)

    relatorio = {
        "gerado_em": agora().isoformat(),
        "previsoes_registradas": len(previsoes),
        "partidas_auditadas": total,
        "partidas_pendentes_ou_sem_placar": pendentes,
        "ids_sem_correspondencia_na_base": sem_correspondencia,
        "registros_invalidos_ou_sem_prova_pre_jogo": invalidas,
        "mercados": resumo,
        "regra_de_auditoria": "Acerto significa previsão igual ao resultado real do mercado. BTTS NÃO é acerto quando não houve gols dos dois lados.",
        "observacao": "Somente previsões com registro anterior ao início são elegíveis."
    }

    with open(RELATORIO_JSON, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)

    txt = [
        "AUDITORIA DE PREVISÕES BTTS",
        "=" * 50,
        f"Previsões registradas: {len(previsoes)}",
        f"Partidas auditadas: {total}",
        f"Pendentes/sem placar: {len(pendentes)}",
        f"Sem correspondência na base: {len(sem_correspondencia)}",
        f"Inválidas/sem prova pré-jogo: {len(invalidas)}",
        "",
        "RESULTADOS POR MERCADO"
    ]
    for mercado, dados in resumo.items():
        txt.append(
            f"{mercado}: {dados['acertos']} acertos / {dados['erros']} erros "
            f"| assertividade: {dados['assertividade_pct']}%"
        )
    txt += [
        "",
        "CRITÉRIO: previsão correta = acerto, seja SIM ou NÃO.",
        "Previsões sem registro comprovadamente anterior ao início não entram na assertividade."
    ]
    with open(RELATORIO_TXT, "w", encoding="utf-8") as f:
        f.write("\n".join(txt) + "\n")

    print("\nAUDITORIA CONCLUÍDA")
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))
    print("\nRelatórios:", RELATORIO_JSON, RELATORIO_CSV, RELATORIO_TXT)

def main():
    parser = argparse.ArgumentParser(
        description="Registro imutável e auditoria de previsões pré-jogo BTTS."
    )
    sub = parser.add_subparsers(dest="acao", required=True)

    sub.add_parser("iniciar", help="Cria o arquivo de registros, se não existir.")
    sub.add_parser("auditar", help="Compara previsões registradas com os placares da base.")

    r = sub.add_parser("registrar", help="Registra uma previsão antes do início da partida.")
    r.add_argument("--match-id", required=True)
    r.add_argument("--inicio", required=True, help="ISO 8601 com fuso, ex.: 2026-12-22T19:00:00-03:00")
    r.add_argument("--mandante", required=True)
    r.add_argument("--visitante", required=True)
    r.add_argument("--competicao", default="")
    r.add_argument("--btts", required=True, choices=["SIM", "NÃO", "sim", "não"])
    r.add_argument("--over15", required=True, choices=["SIM", "NÃO", "sim", "não"])
    r.add_argument("--resultado", required=True, choices=["1", "X", "2"])
    r.add_argument("--percentual-btts", type=float)
    r.add_argument("--odd-btts", type=float)
    r.add_argument("--odd-over15", type=float)
    r.add_argument("--odd-1x2", type=float)
    r.add_argument("--metodo", default="BTTS V3.0 - a confirmar")
    r.add_argument("--observacao", default="")

    args = parser.parse_args()
    if args.acao == "iniciar":
        os.makedirs("data", exist_ok=True)
        if not os.path.exists(ARQUIVO):
            open(ARQUIVO, "a", encoding="utf-8").close()
        print("Arquivo de previsões preparado:", ARQUIVO)
        print("Nenhuma previsão foi criada.")
    elif args.acao == "registrar":
        registrar(args)
    elif args.acao == "auditar":
        auditar()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("ERRO:", e)
        sys.exit(1)
