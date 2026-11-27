from pathlib import Path

import pandas as pd
import pytest

import core_fusao as cf

BASE = Path(__file__).resolve().parent.parent / "plataforma" / "base_apolices_limpa.csv"


@pytest.fixture(scope="module")
def carteira():
    df = pd.read_csv(BASE)
    cf.calibrar_faixas(df)
    return cf.calcular_score_base(df)


def avaliar(carteira, linha=0, **tel):
    valores = dict(inclinacao_g=2.0, vibracao_rms=0.3, dist_obstaculo_cm=-1.0,
                   temperatura_c=27.0, umidade_pct=50.0)
    valores.update(tel)
    perfil = carteira.iloc[linha].to_dict()
    return cf.fundir(score_base=float(perfil["score_base"]), telemetria=valores, perfil=perfil)


def test_base_tem_150_apolices_e_score_dentro_da_escala(carteira):
    assert len(carteira) == 150
    assert carteira["score_base"].between(0, 100).all()


def test_base_sem_coluna_obrigatoria_falha_alto():
    df = pd.read_csv(BASE).drop(columns=["UF"])
    with pytest.raises(cf.ContratoBaseError):
        cf.calcular_score_base(df)


# os tres momentos da maquete, no equipamento de demonstracao COL-000
@pytest.mark.parametrize("tel, esperado", [
    ({}, "verde"),
    ({"inclinacao_g": 16.0, "vibracao_rms": 0.9, "umidade_pct": 55.0}, "amarelo"),
    ({"inclinacao_g": 19.0, "vibracao_rms": 1.4, "dist_obstaculo_cm": 90.0, "umidade_pct": 90.0}, "vermelho"),
])
def test_cenarios_da_maquete(carteira, tel, esperado):
    assert avaliar(carteira, **tel).faixa == esperado


@pytest.mark.parametrize("tel", [{"inclinacao_g": 25.0}, {"dist_obstaculo_cm": 35.0}])
def test_limiar_critico_forca_vermelho_ate_no_menor_perfil(carteira, tel):
    menor = int(carteira["score_base"].idxmin())
    r = avaliar(carteira, linha=menor, **tel)
    assert r.override_seguranca
    assert r.faixa == "vermelho"


def test_sensor_ausente_nao_penaliza(carteira):
    com = avaliar(carteira, temperatura_c=27.0, umidade_pct=50.0)
    sem = avaliar(carteira, temperatura_c=None, umidade_pct=None)
    assert sem.score_final == com.score_final


def test_mesma_entrada_mesmo_resultado(carteira):
    assert avaliar(carteira, inclinacao_g=18.0) == avaliar(carteira, inclinacao_g=18.0)
