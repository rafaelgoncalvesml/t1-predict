import hashlib
import hmac
import os
import sys
from pathlib import Path

import pytest

PLATAFORMA = Path(__file__).resolve().parent.parent / "plataforma"
sys.path.insert(0, str(PLATAFORMA))

# chave descartavel, so para os testes; o dispositivo real usa a dele
CHAVE = "chave-de-teste-nao-usar-em-campo"
os.environ["T1_HMAC_T1_CART_01"] = CHAVE
os.environ["T1_BASE_PATH"] = str(PLATAFORMA / "base_apolices_limpa.csv")


@pytest.fixture
def api(tmp_path):
    """Servico de telemetria zerado, gravando o CSV numa pasta temporaria."""
    import api_telemetria as at

    at.ARQUIVO_CSV = tmp_path / "telemetria.csv"
    for estado in (at._serie, at._ultimo, at._ultima_seq, at._avaliadores):
        estado.clear()
    app = at.criar_app()
    return app.test_client()


@pytest.fixture
def leitura():
    def montar(seq, equip="COL-000", estado="VERDE", **tel):
        valores = dict(inclinacao_g=2.0, vibracao_rms=0.3, dist_obstaculo_cm=-1.0,
                       temperatura_c=27.0, umidade_pct=50.0)
        valores.update(tel)
        corpo = {"schema_v": "1.0", "device_id": "T1-CART-01", "equip_id": equip,
                 "seq": seq, "uptime_ms": seq * 1000, "tel": valores,
                 "edge": {"estado": estado, "regra": "-", "fw": "2.0.0"}}
        partes = ["T1-CART-01", str(seq)]
        partes += ["null" if v is None else f"{v:.2f}" for v in valores.values()]
        partes.append(estado)
        corpo["hmac"] = hmac.new(CHAVE.encode(), "|".join(partes).encode(), hashlib.sha256).hexdigest()
        return corpo

    return montar
