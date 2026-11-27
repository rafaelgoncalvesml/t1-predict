ROTA = "/telemetria/v1/ingest"


def test_leitura_assinada_e_aceita(api, leitura):
    r = api.post(ROTA, json=leitura(1))
    assert r.status_code == 202
    corpo = r.get_json()
    assert corpo["faixa"] == "verde"
    assert corpo["score_final"] == 57.8


def test_payload_adulterado_leva_401(api, leitura):
    corpo = leitura(1)
    corpo["tel"]["inclinacao_g"] = 40.0  # alterado depois de assinar
    r = api.post(ROTA, json=corpo)
    assert r.status_code == 401
    assert r.get_json()["erro"] == "assinatura_invalida"


def test_dispositivo_sem_chave_leva_401(api, leitura):
    corpo = leitura(1)
    corpo["device_id"] = "T1-CART-99"
    assert api.post(ROTA, json=corpo).status_code == 401


def test_reenvio_da_mesma_sequencia_leva_409(api, leitura):
    corpo = leitura(7)
    assert api.post(ROTA, json=corpo).status_code == 202
    assert api.post(ROTA, json=corpo).status_code == 409


def test_valor_fora_da_faixa_leva_400(api, leitura):
    r = api.post(ROTA, json=leitura(1, inclinacao_g=120.0))
    assert r.status_code == 400
    assert r.get_json()["campo"] == "tel.inclinacao_g"


def test_versao_de_formato_errada_leva_422(api, leitura):
    corpo = leitura(1)
    corpo["schema_v"] = "0.9"
    assert api.post(ROTA, json=corpo).status_code == 422


def test_consultas_devolvem_o_que_foi_enviado(api, leitura):
    api.post(ROTA, json=leitura(1, equip="COL-099"))
    api.post(ROTA, json=leitura(2, equip="COL-024", inclinacao_g=27.0, estado="VERMELHO"))

    ultimo = api.get("/telemetria/v1/ultimo/COL-024").get_json()
    assert ultimo["tel_inclinacao_g"] == 27.0
    assert ultimo["override_seguranca"] is True

    assert api.get("/telemetria/v1/serie/COL-099").get_json()["n"] == 1

    frota = api.get("/telemetria/v1/frota").get_json()["equipamentos"]
    assert [e["equip_id"] for e in frota] == ["COL-024", "COL-099"]


def test_equipamento_sem_leitura_leva_404(api):
    assert api.get("/telemetria/v1/ultimo/COL-140").status_code == 404


def test_farol_sobe_em_duas_leituras_e_desce_em_cinco(api, leitura):
    def faixa(seq, **tel):
        return api.post(ROTA, json=leitura(seq, **tel)).get_json()["faixa"]

    rampa = dict(inclinacao_g=16.0, vibracao_rms=0.9)
    assert faixa(1, **rampa) == "verde"
    assert faixa(2, **rampa) == "amarelo"
    descida = [faixa(s) for s in range(3, 8)]
    assert descida == ["amarelo"] * 4 + ["verde"]
