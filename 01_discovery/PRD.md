# PRD AGÊNTICO — ParkShare

**Fase:** Modeling (B-MAD) · **Status:** Pronto para handoff ao Tech Lead (TAD) · **Owner:** Product Lead (Claudete)
**Input:** `01_discovery/BUSINESS_PLAN.md` (Fase Briefing, fechada em 2026-08-02)

<business_rules_and_constraints>
  <rule id="C-01">Escrow/pagamento é 100% mockado. Nenhuma chamada a PSP real. Estados: `PENDENTE` → `RETIDO` → `LIBERADO` | `REVERTIDO`.</rule>
  <rule id="C-02">Integração de portaria é simulação de webhook. Nenhuma chamada a sistema físico real de terceiros.</rule>
  <rule id="C-03">CPF e placa de veículo: mascarados/hasheados em persistência. Não-negociável mesmo em ambiente de demo.</rule>
  <rule id="C-04">Infraestrutura free-tier / custo mínimo. Toda dependência de infraestrutura (storage, fila, cache, PSP, webhook de portaria) deve estar isolada atrás de portas (interfaces) — troca de provedor ou upgrade para produção não pode exigir reescrita do core.</rule>
  <rule id="C-05">Stack de referência do backend: FastAPI + SQLAlchemy + Pydantic + PyJWT + Passlib(bcrypt). Desvio exige justificativa de trade-off da Barbara/Sophi.</rule>
  <rule id="C-06">`mvp-simples/ParkShare_MVP.html` é referência de UX/intenção visual. Proibido herdar o HTML/JS diretamente como codebase — Jony formaliza Design Tokens a partir dele antes de qualquer implementação do Doug.</rule>
  <rule id="C-07">Disputa de dano ao veículo/vaga está fora de escopo do MVP (decisão do stakeholder, 2026-08-02). Nenhuma user story ou critério de aceite deste PRD cobre esse cenário — ver `out_of_scope`.</rule>
</business_rules_and_constraints>

<user_stories>
  <story id="US-01" actor="Anfitrião">
    Como anfitrião, quero cadastrar minha vaga com fotos, tamanho de veículo suportado, localização e janelas de disponibilidade, para gerar renda extra quando estou fora de casa.
  </story>
  <story id="US-02" actor="Motorista">
    Como motorista, quero buscar vagas por geolocalização e reservar por período, garantindo que terei onde estacionar antes de chegar ao destino.
  </story>
  <story id="US-03" actor="Sistema">
    Como sistema, preciso gerar um código de acesso temporário (via simulação de webhook para a portaria) para que o motorista entre no condomínio apenas no horário reservado.
  </story>
</user_stories>

<functional_requirements>
  <fr id="FR-01" name="Gestão de Vagas">CRUD de vagas: fotos, tamanho (pequeno/médio/grande), localização (lat/long), janelas de disponibilidade (dia da semana + horário).</fr>
  <fr id="FR-02" name="Motor de Busca / Matching">Busca por raio de proximidade (geofencing) e filtro por tipo/tamanho de veículo compatível com a vaga.</fr>
  <fr id="FR-03" name="Checkout &amp; Escrow (mock)">Máquina de estados de pagamento: retenção no ato da reserva, liberação ao anfitrião após check-out confirmado, reversão em caso de cancelamento/recusa.</fr>
  <fr id="FR-04" name="Integração de Acesso (simulada)">Ao início da janela reservada, o sistema dispara um evento simulado de liberação de acesso (webhook mock) e trata falha desse evento como caminho de erro de primeira classe, não exceção não tratada.</fr>
</functional_requirements>

<non_functional_requirements>
  <nfr id="NFR-01" category="Performance">Budget de latência p95 &lt; 800ms por endpoint, calibrado para tolerar cold start de infraestrutura free-tier. Nenhuma chamada síncrona bloqueante para o webhook de portaria — deve ser assíncrona/enfileirada mesmo mockada, para não acoplar a UX de reserva à simulação de acesso.</nfr>
  <nfr id="NFR-02" category="Segurança">CPF e placa mascarados/hasheados em repouso (C-03). Autenticação via JWT. Toda entrada externa validada na borda (schemas Pydantic) antes de tocar a camada de domínio.</nfr>
  <nfr id="NFR-03" category="Portabilidade/Infra">Toda integração de infraestrutura (banco, fila, PSP mock, webhook mock) implementada como adapter atrás de porta/interface (C-04). Critério de aceite arquitetural: trocar o provedor de banco free-tier por outro não pode tocar a camada de domínio.</nfr>
  <nfr id="NFR-04" category="Confiabilidade">Concorrência: duas reservas não podem confirmar a mesma janela de horário para a mesma vaga (constraint de unicidade/lock otimista na camada de persistência, não apenas validação de aplicação).</nfr>
</non_functional_requirements>

<gherkin_acceptance_criteria>

  Feature: Cadastro de vaga (US-01 / FR-01)

    Scenario: Anfitrião cadastra vaga com sucesso
      Dado que o anfitrião está autenticado
      Quando ele submete fotos, tamanho de veículo suportado, localização e ao menos uma janela de disponibilidade
      Então a vaga é criada com status "ativa" e passa a aparecer no motor de busca

    Scenario: Vaga denunciada como fraudulenta
      Dado que uma vaga está com status "ativa"
      Quando um usuário reporta que a localização ou foto não correspondem à realidade
      Então a vaga muda para status "em_analise" e é removida do motor de busca até revisão manual

  Feature: Busca e reserva (US-02 / FR-02)

    Scenario: Motorista busca e reserva com sucesso
      Dado que existem vagas ativas dentro do raio de busca compatíveis com o tamanho do veículo
      Quando o motorista seleciona uma janela de horário disponível
      Então o sistema cria a reserva com status "confirmada" e inicia a retenção do pagamento mock (FR-03)

    Scenario: Duas reservas concorrentes na mesma janela (NFR-04)
      Dado que dois motoristas tentam reservar a mesma vaga na mesma janela de horário simultaneamente
      Quando ambas as requisições chegam ao sistema
      Então apenas uma reserva é confirmada e a segunda recebe erro determinístico de "janela indisponível", sem duplicidade de estado

    Scenario: No-show do motorista
      Dado que uma reserva está "confirmada" e a janela de horário reservada terminou
      Quando o motorista nunca inicia o acesso à vaga
      Então a reserva muda para status "no_show", a vaga é liberada para nova busca, e a penalidade de cancelamento tardio (se aplicável) é registrada

  Feature: Escrow / pagamento mock (FR-03 / C-01)

    Scenario: Liberação de pagamento após check-out confirmado
      Dado que uma reserva está "confirmada" e o pagamento mock está "RETIDO"
      Quando o motorista confirma o check-out dentro da janela reservada
      Então o pagamento mock muda para "LIBERADO" e a reserva é encerrada como "concluída"

    Scenario: Pagamento mock recusado ou expirado
      Dado que uma reserva foi criada e o pagamento mock está "PENDENTE"
      Quando o mock simula recusa ou expiração antes da confirmação
      Então a reserva é revertida automaticamente para "disponível" e nenhuma cobrança é aplicada

  Feature: Acesso simulado à portaria (US-03 / FR-04 / C-02)

    Scenario: Geração de código de acesso no início da janela reservada
      Dado que uma reserva está "confirmada" e o horário de início foi atingido
      Quando o sistema dispara o evento simulado de liberação de acesso
      Então um código de acesso temporário é gerado e associado à reserva, válido apenas durante a janela reservada

    Scenario: Falha simulada do webhook de portaria
      Dado que o sistema tenta disparar o evento simulado de liberação de acesso
      Quando o mock retorna falha
      Então a reserva é marcada com status de alerta "acesso_pendente" e o evento é reenfileirado para nova tentativa, sem derrubar o fluxo de reserva

  Feature: Overstay e ocupação indevida (regra de negócio crítica)

    Scenario: Overstay do motorista
      Dado que uma reserva confirmada ultrapassa o horário de término
      Quando o motorista ainda não confirmou o check-out
      Então o sistema aplica cobrança proporcional ao tempo excedente e notifica o anfitrião

    Scenario: Ocupação indevida por terceiro
      Dado que uma vaga está reservada para um motorista em uma janela específica
      Quando o sistema identifica que a vaga foi ocupada sem reserva confirmada correspondente
      Então o evento é registrado como "ocupação_indevida" associado à vaga, visível ao anfitrião, sem acionar arbitragem automática de disputa

  Feature: Cancelamento e sincronização de agenda

    Scenario: Anfitrião cancela reserva em cima da hora
      Dado que uma reserva está "confirmada" e falta menos do que o limite mínimo de antecedência definido para cancelamento sem custo
      Quando o anfitrião cancela a reserva
      Então a política de cancelamento com penalidade é aplicada e o motorista é notificado imediatamente

</gherkin_acceptance_criteria>

<out_of_scope>
  - Disputa de dano ao veículo/vaga (C-07): nenhuma arbitragem, evidência fotográfica pós-uso ou reembolso por dano nesta fase. Roadmap pós-MVP.
  - Integração real de pagamento (PSP) e integração real de controle de acesso físico: nesta fase são mock/simulação por decisão de escopo (C-01, C-02), não lacuna técnica.
  - Moderação automática de fraude de cadastro: MVP trata via denúncia + análise manual, não detecção automatizada.
</out_of_scope>

<handoff_to_tech_lead>
  Barbara, o PRD está fechado e este documento é a fonte de verdade para o TECHNICAL_ARCHITECTURE_DESIGN. Linhas vermelhas que preciso que você defenda estritamente:
  - NFR-03: qualquer acesso a banco, fila, PSP mock ou webhook mock tem que passar por uma porta/interface. Se o TAD acoplar diretamente a um SDK de provedor free-tier no domínio, está violando C-04 e minha aprovação de Business Plan.
  - NFR-04: a unicidade de reserva por janela/vaga precisa ser garantida na camada de persistência (constraint ou lock), não só validada na aplicação — já mapeei a race condition como cenário de aceite formal.
  - C-03: mascaramento de CPF/placa não é opcional nem adiável para depois do MVP.
  Após o TAD, sinalize de volta antes de autorizar a Fase de Automation — quero revisar se alguma restrição técnica sua invalida algum critério de aceite Gherkin acima.
</handoff_to_tech_lead>
