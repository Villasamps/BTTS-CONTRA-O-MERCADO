import importlib.util
import json
import os
import tempfile
import unittest
from argparse import Namespace
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

CAMINHO = "scripts/controle_previsoes_btts.py"
SPEC = importlib.util.spec_from_file_location("controle_btts", CAMINHO)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)

FUSO = ZoneInfo("America/Sao_Paulo")

class TesteControlePrevisoes(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.raiz = self.temp.name
        self.arquivo_original = mod.ARQUIVO
        self.base_original = mod.BASE
        self.json_original = mod.RELATORIO_JSON
        self.csv_original = mod.RELATORIO_CSV
        self.txt_original = mod.RELATORIO_TXT

        mod.ARQUIVO = os.path.join(self.raiz, "data", "previsoes.jsonl")
        mod.BASE = os.path.join(self.raiz, "base.json")
        mod.RELATORIO_JSON = os.path.join(self.raiz, "auditoria.json")
        mod.RELATORIO_CSV = os.path.join(self.raiz, "auditoria.csv")
        mod.RELATORIO_TXT = os.path.join(self.raiz, "auditoria.txt")

        os.makedirs(os.path.dirname(mod.ARQUIVO), exist_ok=True)

    def tearDown(self):
        mod.ARQUIVO = self.arquivo_original
        mod.BASE = self.base_original
        mod.RELATORIO_JSON = self.json_original
        mod.RELATORIO_CSV = self.csv_original
        mod.RELATORIO_TXT = self.txt_original
        self.temp.cleanup()

    def args(self, **alteracoes):
        dados = {
            "match_id": "JOGO-TESTE-001",
            "inicio": "2099-12-20T20:00:00-03:00",
            "mandante": "Equipe A",
            "visitante": "Equipe B",
            "competicao": "Liga Teste",
            "btts": "SIM",
            "over15": "SIM",
            "resultado": "X",
            "percentual_btts": 75.0,
            "odd_btts": 1.80,
            "odd_over15": 1.30,
            "odd_1x2": 3.00,
            "metodo": "TESTE",
            "observacao": "Registro automatizado"
        }
        dados.update(alteracoes)
        return Namespace(**dados)

    def test_01_registro_pre_jogo(self):
        mod.registrar(self.args())
        registros = mod.carregar_previsoes()
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0]["previsao_btts"], "SIM")

    def test_02_bloqueio_de_duplicidade(self):
        mod.registrar(self.args())
        with self.assertRaisesRegex(ValueError, "já existe previsão"):
            mod.registrar(self.args())

    def test_03_bloqueio_depois_do_inicio(self):
        inicio = (datetime.now(FUSO) - timedelta(minutes=10)).isoformat()
        with self.assertRaisesRegex(ValueError, "já começou"):
            mod.registrar(self.args(inicio=inicio))

    def test_04_rejeita_btts_invalido(self):
        with self.assertRaisesRegex(ValueError, "BTTS deve ser"):
            mod.registrar(self.args(btts="TALVEZ"))

    def test_05_rejeita_over_invalido(self):
        with self.assertRaisesRegex(ValueError, "Over 1.5"):
            mod.registrar(self.args(over15="TALVEZ"))

    def test_06_rejeita_resultado_invalido(self):
        with self.assertRaisesRegex(ValueError, "Resultado deve ser"):
            mod.registrar(self.args(resultado="4"))

    def test_07_auditoria_sim_e_nao(self):
        partidas = [
            {
                "match_id": "SIM-001",
                "data": "2026-12-01",
                "mandante": "Equipe A",
                "visitante": "Equipe B",
                "gols_mandante": 1,
                "gols_visitante": 1
            },
            {
                "match_id": "NAO-001",
                "data": "2026-12-02",
                "mandante": "Equipe C",
                "visitante": "Equipe D",
                "gols_mandante": 2,
                "gols_visitante": 0
            }
        ]
        with open(mod.BASE, "w", encoding="utf-8") as f:
            json.dump(partidas, f)

        registros = [
            {
                "match_id": "SIM-001",
                "registrado_em": "2026-11-30T10:00:00-03:00",
                "inicio_partida": "2026-12-01T18:00:00-03:00",
                "mandante": "Equipe A",
                "visitante": "Equipe B",
                "previsao_btts": "SIM",
                "previsao_over15": "SIM",
                "previsao_1x2": "X"
            },
            {
                "match_id": "NAO-001",
                "registrado_em": "2026-12-01T10:00:00-03:00",
                "inicio_partida": "2026-12-02T18:00:00-03:00",
                "mandante": "Equipe C",
                "visitante": "Equipe D",
                "previsao_btts": "NÃO",
                "previsao_over15": "SIM",
                "previsao_1x2": "1"
            }
        ]
        with open(mod.ARQUIVO, "w", encoding="utf-8") as f:
            for r in registros:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

        mod.auditar()

        with open(mod.RELATORIO_JSON, encoding="utf-8") as f:
            rel = json.load(f)

        self.assertEqual(rel["partidas_auditadas"], 2)
        self.assertEqual(rel["mercados"]["BTTS"]["acertos"], 2)
        self.assertEqual(rel["mercados"]["BTTS"]["assertividade_pct"], 100.0)
        self.assertEqual(rel["mercados"]["OVER_1_5"]["acertos"], 2)
        self.assertEqual(rel["mercados"]["RESULTADO_1X2"]["acertos"], 2)

    def test_08_registro_pos_jogo_nao_entra_na_auditoria(self):
        partidas = [{
            "match_id": "ATRASADO-001",
            "data": "2026-12-01",
            "mandante": "Equipe A",
            "visitante": "Equipe B",
            "gols_mandante": 1,
            "gols_visitante": 0
        }]
        with open(mod.BASE, "w", encoding="utf-8") as f:
            json.dump(partidas, f)

        registros = [{
            "match_id": "ATRASADO-001",
            "registrado_em": "2026-12-01T20:00:00-03:00",
            "inicio_partida": "2026-12-01T18:00:00-03:00",
            "mandante": "Equipe A",
            "visitante": "Equipe B",
            "previsao_btts": "NÃO",
            "previsao_over15": "NÃO",
            "previsao_1x2": "1"
        }]
        with open(mod.ARQUIVO, "w", encoding="utf-8") as f:
            for r in registros:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

        mod.auditar()

        with open(mod.RELATORIO_JSON, encoding="utf-8") as f:
            rel = json.load(f)

        self.assertEqual(rel["partidas_auditadas"], 0)
        self.assertEqual(len(rel["registros_invalidos_ou_sem_prova_pre_jogo"]), 1)

if __name__ == "__main__":
    unittest.main(verbosity=2)
