# TECHNICAL_ARCHITECTURE_DESIGN — ParkShare

**Fase:** Modeling (B-MAD) · **Owner:** Tech Lead (Barbara) · **Input:** `01_discovery/PRD.md`
**Veredito de viabilidade:** Sem impedimento técnico. Escopo (mock de escrow, mock de acesso, free-tier) é compatível com Arquitetura Hexagonal padrão sem gambiarra. Autorizado para Automation.

<architectural_style>
Hexagonal (Ports & Adapters) + núcleo de domínio agnóstico de framework, em conformidade com C-04/C-05/NFR-03 do PRD. O domínio não importa FastAPI, SQLAlchemy nem nenhum SDK de infraestrutura.
</architectural_style>

<bounded_contexts>
  <context name="Identidade">Usuário (anfitrião/motorista), autenticação, CPF/placa mascarados (C-03).</context>
  <context name="Vagas">Cadastro, disponibilidade, geolocalização, status (ativa/em_analise).</context>
  <context name="Reservas">Ciclo de vida da reserva, concorrência de janela (NFR-04), overstay, cancelamento.</context>
  <context name="Pagamento">Máquina de estados de escrow mock (C-01), isolada atrás de `PaymentGateway`.</context>
  <context name="Acesso">Simulação de webhook de portaria (C-02), isolada atrás de `AccessGateway`.</context>
</bounded_contexts>

<folder_structure>
```
parkshare/backend/
  app/
    domain/
      entities.py        # Usuario, Vaga, Reserva — entidades com comportamento, não anêmicas
      value_objects.py   # Janela, StatusReserva, StatusPagamento, Localizacao
      exceptions.py       # DomainError e subclasses (JanelaIndisponivelError, etc.)
      use_cases/
        cadastrar_vaga.py
        buscar_vagas.py
        criar_reserva.py
        confirmar_checkout.py
        cancelar_reserva.py
        processar_overstay.py
        gerar_acesso.py
        reportar_vaga.py
    ports/
      repositories.py     # VagaRepository, ReservaRepository, UsuarioRepository (Protocol/ABC)
      gateways.py         # PaymentGateway, AccessGateway (Protocol/ABC)
    adapters/
      db/
        models.py         # modelos SQLAlchemy (mapeiam para entidades, não são as entidades)
        session.py
        sqlalchemy_repositories.py
      payment/
        mock_payment_gateway.py
      access/
        mock_access_gateway.py
      security/
        jwt_auth.py
        masking.py        # hash/mascaramento de CPF e placa (C-03)
    api/
      main.py
      deps.py             # injeção de dependência: monta use cases com adapters concretos
      schemas.py          # DTOs Pydantic (entrada/saída) — nunca vazam entidades de domínio
      routers/
        auth.py
        vagas.py
        reservas.py
    config.py             # variáveis de ambiente (DB URL, JWT secret) — nunca hardcoded
  tests/
    unit/                 # domínio com fakes in-memory, sem DB
    integration/          # API com TestClient + SQLite in-memory
  requirements.txt
  requirements-dev.txt
```
</folder_structure>

<data_model>
  - **usuarios**: id, nome, email, senha_hash, cpf_hash
  - **vagas**: id, anfitriao_id, latitude, longitude, tamanho_suportado, fotos (json), status (ativa|em_analise), ocorrencias_ocupacao_indevida (json), janelas_disponibilidade (tabela filha)
  - **reservas**: id, vaga_id, motorista_id, placa_hash, tamanho_veiculo, janela_inicio, janela_fim, status (pendente|confirmada|concluida|cancelada|no_show), status_pagamento (pendente|retido|liberado|revertido), codigo_acesso, acesso_pendente, overstay_cobranca, penalidade_cancelamento, criado_em

  Trade-off de escopo assumido por Sophi: não há tabela separada de "veículos" pré-cadastrados — placa (mascarada) e tamanho do veículo são informados no momento da reserva, não em um CRUD prévio. Reduz superfície do MVP sem violar nenhuma regra crítica do PRD (a validação de placa continua ocorrendo antes da confirmação da reserva).

  Constraint de concorrência (NFR-04): índice único composto em `(vaga_id, janela_inicio, janela_fim)` sobre reservas com status ativo (`pendente`, `confirmada`), garantido no banco — não apenas checado em código. Adapter traduz a violação de constraint (IntegrityError) em `JanelaIndisponivelError` de domínio.
</data_model>

<ports_and_adapters_contracts>
  - `VagaRepository`: `salvar`, `buscar_por_id`, `buscar_por_raio(lat, long, raio_km, tamanho)`, `buscar_por_anfitriao(anfitriao_id)` (suporta a tela "minhas vagas" do frontend).
  - `ReservaRepository`: `salvar` (única fonte de verdade da exclusividade de janela — levanta `JanelaIndisponivelError` traduzindo o `IntegrityError` do índice único), `buscar_por_id`, `buscar_por_motorista(motorista_id)`, `buscar_por_vaga(vaga_id)` (suportam "minhas reservas" e a visão do anfitrião sobre reservas de uma vaga).
  - `PaymentGateway` (mock): `reter(reserva_id, valor)`, `liberar(reserva_id)`, `reverter(reserva_id)`. Implementação mock apenas transiciona estado local — nenhuma chamada de rede.
  - `AccessGateway` (mock): `disparar_liberacao(reserva_id)` retorna sucesso/falha simulados (taxa de falha configurável via `config.py` para exercitar o caminho de erro do NFR-01/FR-04).
</ports_and_adapters_contracts>

<infra_and_deploy_free_tier>
  - Banco: SQLite em dev/teste; Postgres free-tier (Neon/Supabase) em "produção" de demonstração — troca é apenas a connection string em `config.py`, sem tocar `domain/` nem `adapters/db/sqlalchemy_repositories.py` além da URL.
  - Hosting API: Render/Railway free tier (cold start tolerado pelo NFR-01, budget de 800ms calibrado para isso).
  - Sem fila real (ex: Redis/SQS) nesta fase — o "reenfileiramento" do NFR-01/FR-04 (falha de webhook) é resolvido com retry em processo (background task do FastAPI), não infraestrutura de mensageria paga. Se evoluir para produção, a porta `AccessGateway` absorve a troca sem alterar use cases.
</infra_and_deploy_free_tier>

<non_negotiable_lines_for_automation>
  - Nenhum use case em `domain/use_cases/` pode importar `sqlalchemy`, `fastapi` ou qualquer SDK de infraestrutura. Se isso acontecer, é bloqueio de code review, não nota de melhoria.
  - Toda entrada de API passa por schema Pydantic antes de chegar ao use case (nunca dict cru).
  - CPF e placa passam por `adapters/security/masking.py` antes de qualquer persistência — nunca em texto plano, nem em log.
  - Cobertura de teste no `domain/` é not-negotiable: cada use case tem teste unitário com repositórios fake, cobrindo o cenário Gherkin correspondente do PRD.
</non_negotiable_lines_for_automation>

<handoff_to_automation>
  PRD e TAD validados e sem contradição entre si. Autorizo a Fase de Automation. Sophi/Doug: qualquer decisão de implementação que exija violar uma linha vermelha acima volta para mim antes de seguir.
</handoff_to_automation>
