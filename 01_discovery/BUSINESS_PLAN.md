# BUSINESS_PLAN — ParkShare

**Fase:** Briefing (B-MAD) · **Status:** Fechado — pronto para Modeling (PRD) · **Owner:** Product Lead (Claudete)

<source_input>
Documento bruto: `Ideia de Sistema.docx`. Decisões de escopo confirmadas em sessão de discovery com o stakeholder em 2026-08-02.
</source_input>

<scope_decisions>
- **Natureza do projeto:** Híbrido. MVP acadêmico (Aula-QOS), mas a arquitetura não pode assumir descarte — deve suportar evolução para produto real sem reescrita do core.
- **Escrow/Pagamento:** 100% mockado nesta fase. Nenhuma integração com PSP real (Stripe/PIX). Estado de pago/retido/liberado é uma máquina de estados interna. Isso é uma restrição dura, não uma preguiça de escopo — reintroduzir um PSP real depois exige apenas trocar o adapter atrás da porta `PaymentGateway`, nunca o core.
- **Prazo:** sem deadline rígido declarado. Não é licença para escopo infinito — o MVP permanece definido pelos critérios de aceite do PRD (fase de Modeling), não por tempo disponível.
- **Frontend:** `mvp-simples/ParkShare_MVP.html` é mantido como referência de intenção visual/UX. Não é o codebase de produção — Doug não deve herdar HTML/JS solto sem contrato de componentes; Jony deve extrair dele a intenção de UX e formalizar em Design Tokens antes de qualquer nova implementação.
- **Backend:** codebase antigo (`parkshare/backend`) foi descartado. Mantém-se apenas a escolha de stack como referência técnica: FastAPI + SQLAlchemy + Pydantic + PyJWT + Passlib(bcrypt). Sophi decide se mantém ou substitui, mas qualquer desvio da stack de referência precisa de justificativa de trade-off (MINDSET-01 do Tech Lead).
</scope_decisions>

<value_proposition>
Plataforma peer-to-peer que conecta donos de vagas de garagem residencial ociosas (anfitriões) a motoristas que precisam de estacionamento seguro por período determinado, orquestrando reserva, acesso ao condomínio e liquidação financeira em um único fluxo.

Diferencial: não é uma lista estática de vagas — é a orquestração transacional completa (busca → reserva → acesso → liquidação → penalidade) que elimina o atrito de negociação informal que hoje acontece fora de qualquer plataforma (grupos de WhatsApp de condomínio, acordos verbais).
</value_proposition>

<roi_analysis>
ROI não é medido em receita nesta fase (projeto híbrido/acadêmico) — é medido em:
1. **Prova de arquitetura:** o core (matching, reserva, escrow-state-machine, overstay) funciona isolado de infraestrutura, testável em memória, pronto para receber um PSP real sem retrabalho.
2. **Complexidade técnica coberta:** o escopo já força a squad a resolver geofencing, concorrência (race condition em reservas simultâneas), máquina de estados financeira e simulação de integração externa — isso é o que dá densidade técnica ao trabalho.
3. **Opcionalidade preservada:** se o projeto migrar para produto real, o esforço de troca de mock→PSP real e simulação→webhook real de portaria deve ser incremental, não uma reescrita.

Custo de não fazer nada (baseline): a alternativa nula é o status quo informal (grupos de WhatsApp, acordos verbais sem penalidade ou garantia de acesso) — não há solução digital concorrente direta mapeada neste discovery.
</roi_analysis>

<kpis>
  <north_star>
    Reservas com check-out confirmado por semana. Mede se o ciclo P2P completo (busca → reserva → acesso → liquidação) de fato fecha ponta a ponta, não apenas se vagas são cadastradas ou buscadas.
  </north_star>
  <guardrail>
    % de reservas com disputa de overstay/penalidade não resolvida. Impede que crescimento de volume de reservas mascare um sistema de confiança quebrado entre anfitrião e motorista.
  </guardrail>
</kpis>

<cagan_risk_matrix>
  <risk name="Valor">
    Não validado neste discovery. JTBD assumido ("anfitrião quer renda extra de vaga ociosa") mas sem evidência de que o anfitrião trocará a inércia/incômodo de ter estranhos no prédio por essa renda. Risco aberto — recomendo validação qualitativa mínima (mesmo que simulada/hipotética, dado o contexto acadêmico) antes de expandir o MVP além do fluxo núcleo.
  </risk>
  <risk name="Usabilidade">
    Real. Busca por geolocalização + reserva por janela de tempo + código de acesso temporário é um fluxo com múltiplos pontos de fricção (mobile, tempo real). Delego para Jony formalizar os estados [LOADING]/[EMPTY]/[ERROR] de cada etapa — nenhuma tela pode assumir happy path.
  </risk>
  <risk name="Viabilidade Técnica">
    Moderado. Geofencing + matching + máquina de estados de escrow (mesmo mockada) + concorrência em reservas simultâneas do mesmo slot exigem desenho cuidadoso. Delego para Barbara o TECHNICAL_FEASIBILITY_ASSESSMENT formal antes de codificar.
  </risk>
  <risk name="Viabilidade de Negócio">
    Contido para esta fase pela decisão de mock 100% do escrow (elimina exposição a regulação de instituição de pagamento). Risco residual: CPF e placa de veículo são dados pessoais reais sob LGPD desde o primeiro usuário de teste real — mascaramento em persistência é linha vermelha não-negociável, independente de o pagamento ser mockado.
  </risk>
</cagan_risk_matrix>

<constraints>
  <constraint id="C-01">Escrow/pagamento: mock completo. Proibida qualquer integração com PSP real nesta fase.</constraint>
  <constraint id="C-02">Integração de portaria/controle de acesso: simulação via webhook. Proibida integração real com sistemas físicos de terceiros — risco de segurança física fora do escopo do MVP.</constraint>
  <constraint id="C-03">CPF e placa de veículo devem ser mascarados/hasheados em persistência, mesmo em ambiente de demonstração.</constraint>
  <constraint id="C-04">Infraestrutura obrigatoriamente free-tier ou custo mínimo (ex: Render/Railway/Supabase/Neon) durante o MVP. Confirmado pelo stakeholder. Restrição adicional não-negociável: a arquitetura deve permitir evolução para produção (tiers pagos, réplicas, PSP real) sem grande refatoração — isto reforça C-01 e reforça para Barbara/Sophi a obrigatoriedade de Ports & Adapters também na camada de infraestrutura (storage, fila, cache), não só no domínio.</constraint>
  <constraint id="C-05">Stack de referência do backend: FastAPI + SQLAlchemy + Pydantic + PyJWT + Passlib(bcrypt). Desvio requer justificativa de trade-off.</constraint>
  <constraint id="C-06">`mvp-simples/ParkShare_MVP.html` é referência de UX, não codebase de produção.</constraint>
</constraints>

<exception_scenarios_minimum>
  Escopo de disputa do MVP é estritamente sobre uso da vaga (overstay, ocupação indevida). Disputa de dano ao veículo/vaga está fora de escopo — ver `out_of_scope_roadmap`.
  1. Pagamento mock é "recusado"/expira — reserva deve reverter automaticamente para disponível.
  2. No-show do motorista — vaga permanece bloqueada por quanto tempo antes de liberar novamente?
  3. Duas reservas concorrentes disputando a mesma janela de horário (race condition no motor de matching).
  4. Ocupação indevida — motorista estaciona sem reserva confirmada, ou terceiro ocupa vaga reservada.
  5. Cadastro fraudulento de vaga (endereço/foto não correspondem à realidade).
  6. Falha simulada do webhook de portaria — o sistema precisa de um caminho de erro definido, não apenas o caminho feliz.
</exception_scenarios_minimum>

<out_of_scope_roadmap>
  - **Disputa de dano ao veículo/vaga:** fora do escopo do MVP por decisão do stakeholder (2026-08-02). O sistema não arbitra, não registra evidência fotográfica pós-uso, nem processa reembolso por dano. Fica como item de roadmap pós-MVP — mencionar apenas na seção de limitações do PRD, sem gerar user story nem critério de aceite nesta fase.
</out_of_scope_roadmap>
