# T1 Predict

Prevenção de risco em seguro rural. Um ESP32 instalado na máquina agrícola mede inclinação, vibração, distância até obstáculo, temperatura e umidade. O serviço cruza essas leituras com o perfil da apólice e calcula um score de 0 a 100. O produtor vê um farol com a explicação no portal "Minha Máquina", e a seguradora vê a carteira ordenada por exposição no portal "T1 Predict".

O sistema alerta. Quem decide parar a máquina é o operador.

Projeto acadêmico da FIAP, Squad T1, feito para um desafio de uma seguradora parceira. É um protótipo funcional simulado, sem uso em produção.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| [`plataforma/`](plataforma/) | Versão apresentada no NEXT: os dois portais, o serviço de telemetria, o firmware do ESP32 e a publicação em AWS |
| [`app-ml/`](app-ml/) | Aplicativo Streamlit de risco feito para Machine Learning, com o mesmo motor de score |
| [`testes/`](testes/) | Testes automatizados do motor de score e do serviço de telemetria |

## Como executar

Precisa de Python 3.10 ou superior. Os comandos são para PowerShell, na raiz do repositório.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r plataforma\requirements.txt
```

Os dois portais:

```powershell
cd plataforma
python iniciar_portais.py
```

| Portal | Endereço | Usuário | Quem usa |
|---|---|---|---|
| T1 Predict | http://localhost:8501 | `admin` | subscritor, analista, gestor |
| Minha Máquina | http://localhost:8502 | `produtor` | produtor rural, operador |

O terminal imprime as senhas ao subir. Elas são sorteadas a cada início. Para fixar as suas, defina `T1_SENHA_ADMIN` e `T1_SENHA_PRODUTOR` antes de executar.

### Telemetria ao vivo

Sem o serviço de telemetria os portais funcionam só com o perfil da apólice. Para receber leituras, abra outro terminal:

```powershell
cd plataforma
$env:T1_HMAC_T1_CART_01 = "troque-por-uma-chave-de-32-bytes"
python api_telemetria.py
```

No terminal dos portais, aponte para ele antes de subir:

```powershell
$env:T1_API_BASE = "http://127.0.0.1:5000"
```

No Windows, usar `127.0.0.1` evita uns 2 segundos de espera por consulta que aparecem com `localhost`.

Para gravar o dispositivo, copie `plataforma/firmware/config_exemplo.h` para `config.h`, preencha Wi-Fi, endereço do serviço e a mesma chave, e envie `t1_predict_esp32.ino` pela Arduino IDE. O formato das mensagens está em [`CONTRATO_TELEMETRIA_v1.md`](plataforma/docs/CONTRATO_TELEMETRIA_v1.md).

## Testes

```powershell
pip install pytest
pytest testes
```

O app de ML tem a própria suíte:

```powershell
pip install -r app-ml\requirements-dev.txt
cd app-ml
pytest
```

## Como o score funciona

A primeira camada é o perfil da apólice: modalidade, prêmio líquido, estado e número de coberturas, em uma base de 150 apólices rastreável aos microdados da SUSEP. A segunda é a exposição do momento, vinda do sensor, que multiplica o perfil. Inclinação a partir de 25 graus ou obstáculo a 35 cm ou menos forçam o vermelho, qualquer que seja o score.

O score em uso é um motor de regras. Nenhum modelo de aprendizado de máquina superou o baseline com as variáveis disponíveis na contratação, e o resultado está em [`RESULTADOS_MODELO_sprint4.md`](plataforma/RESULTADOS_MODELO_sprint4.md).

## Diferenças em relação ao que foi mostrado no NEXT

O comportamento é o mesmo. Para publicar este repositório:

- o nome comercial passou a ser T1 Predict, nas telas, arquivos e variáveis de ambiente;
- as senhas de demonstração saíram do código;
- o Plotly foi limitado à versão 5, a usada nos testes, porque a 7 quebra a tela Modelos Preditivos;
- o tema escuro foi declarado em `.streamlit/config.toml`, para a interface não depender do navegador;
- ficaram de fora os notebooks da Sprint 2 (base antiga) e os slides e material comercial.

## Limitações conhecidas

Os testes da Sprint 4 encontraram falhas que continuam no código:

- o bloqueio por tentativas de login nunca dispara;
- a aba "Registrar" permite que qualquer pessoa crie uma conta Admin;
- o usuário do portal do segurado consegue consultar equipamentos que não são dele;
- a tela "Segurança e Acessos" cita TLS 1.3, mas o tráfego do dispositivo é HTTP, protegido só por assinatura HMAC;
- o aviso de override aparece sem o motivo, e o Simulador de Cenários mostra um `</div>` solto;
- os pesos do sensor são limiares definidos pelo grupo, não aprendidos, e a base tem só 14 casos críticos.

Não use com dado real.

## Equipe

Rafael Gonçalves, Charles Augusto Miranda da Silva, Anthony Prado Pereira, Gustavo Reatti Sela, Guilherme Araujo Pinto e Francisco Cândido.

## Licença

Apache 2.0. Ver [LICENSE](LICENSE).
