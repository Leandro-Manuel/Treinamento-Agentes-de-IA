# ParkShare

Marketplace de vagas de estacionamento: anfitriões anunciam vagas ociosas, motoristas
reservam janelas de disponibilidade. MVP acadêmico (CESAR School).

## Arquitetura

O backend segue arquitetura hexagonal (ports & adapters), separando regra de negócio
de infraestrutura:

```
backend/app/
├── domain/            # regra de negócio pura, sem dependência de framework
│   ├── entities.py     # Usuario, Vaga, Reserva — invariantes e transições de estado
│   ├── value_objects.py
│   ├── exceptions.py   # erros de domínio (DomainError e subclasses)
│   └── use_cases/      # um arquivo por caso de uso (CriarReserva, CancelarReserva, ...)
├── ports/              # Protocols que o domínio depende e a infra implementa
│   ├── repositories.py # UsuarioRepository, VagaRepository, ReservaRepository
│   ├── gateways.py     # PaymentGateway, AccessGateway
│   └── security.py     # PasswordHasher, IdentityMasker
├── adapters/           # implementações concretas dos ports
│   ├── db/              # SQLAlchemy: models, session, repositórios
│   ├── security/        # bcrypt, HMAC, JWT
│   ├── payment/         # gateway de pagamento mock
│   └── access/          # gateway de liberação de acesso mock
└── api/                # camada HTTP (FastAPI)
    ├── main.py           # app, CORS, aplica migrations no startup
    ├── deps.py           # injeção de dependências (repos, use cases, auth)
    ├── routers/          # auth, vagas, reservas
    └── schemas.py        # request/response models (Pydantic)
```

Regra de dependência: `domain` não importa nada de `adapters` ou `api`; `use_cases`
só conhecem os `ports` (Protocols), nunca a implementação concreta. Isso é o que
permite testar todo `domain/use_cases` com fakes em memória (`tests/fakes.py`), sem
banco de dados — ver `backend/tests/unit/`.

### Autorização

Não há um campo de "papel" (role) em `Usuario` — anfitrião e motorista são o mesmo
tipo de usuário, e a autorização é feita por **ownership**: cada rota que age sobre
uma vaga ou reserva verifica se o `usuario_id` do token bate com o `anfitriao_id`
da vaga ou o `motorista_id` da reserva (ver `_exigir_*_dono` em
`api/routers/reservas.py` e `api/routers/vagas.py`). Autenticação é via JWT Bearer
token (`Authorization: Bearer <token>`), sem cookies/sessão.

### Frontend

HTML/CSS/JS puro, sem build step nem framework — módulos ES nativos (`<script type="module">`).

```
frontend/
├── index.html, login.html, cadastro.html, conta.html   # páginas públicas/de conta
├── anfitriao/   motorista/                              # páginas por perfil
├── js/
│   ├── api.js        # único módulo que chama fetch — nenhuma view chama fetch direto
│   ├── state.js       # sessão (token/email) em localStorage
│   ├── guard.js        # exigirAutenticacao() — redireciona para login se não autenticado
│   ├── layout.js       # header/nav compartilhado entre páginas
│   ├── config.js       # API_BASE (endereço do backend)
│   └── pages/           # um controlador por página (anfitriao-*, motorista-*, ...)
└── css/
```

Cada página HTML carrega seu controlador correspondente em `js/pages/` como módulo
ES; não existe um roteador client-side — a navegação é feita por links/redirects
normais entre arquivos `.html`.

## Rodando o backend

```bash
cd backend
python -m venv .venv && .venv\Scripts\activate   # ou source .venv/bin/activate no Linux/Mac
pip install -r requirements.txt
uvicorn app.api.main:app --reload
```

Ao subir, o app roda `alembic upgrade head` automaticamente (ver
`_aplicar_migrations()` em `app/api/main.py`) — não é preciso rodar o Alembic à mão
em dev. Para gerar uma nova revisão depois de mudar `adapters/db/models.py`:

```bash
alembic revision --autogenerate -m "descrição da mudança"
```

### Variáveis de ambiente

| Variável | Padrão (dev) | Descrição |
|---|---|---|
| `APP_ENV` | `development` | se `production`, valida que os segredos abaixo não estão nos valores padrão |
| `DATABASE_URL` | `sqlite:///./parkshare.db` | string de conexão SQLAlchemy |
| `JWT_SECRET` | `dev-secret-troque-em-producao` | chave de assinatura dos tokens JWT |
| `MASKING_SECRET` | `dev-masking-secret-troque-em-producao` | chave HMAC para mascarar CPF/placa |
| `JWT_EXPIRA_MINUTOS` | `60` | validade do token |
| `CORS_ORIGINS` | portas locais comuns (5500, 5173, 8080) | lista separada por vírgula das origens do frontend |
| `ACCESS_GATEWAY_TAXA_FALHA` | `0.0` | taxa de falha simulada do gateway de acesso mock |

## Testes

```bash
cd backend
pytest              # unit (domain, com fakes) + integration (API real via TestClient)
```

- `tests/unit/` — um arquivo por use case, sem tocar banco.
- `tests/integration/` — sobe a API completa (`TestClient`) contra um SQLite
  descartável, exercitando os routers ponta a ponta.

O frontend continua sem build step para rodar (HTML/JS servidos estaticamente),
mas tem uma suíte mínima de testes unitários (Vitest + jsdom) para a lógica que
não depende de renderização visual — camada de serviço HTTP (`api.js`), sessão
(`state.js`), guarda de rota (`guard.js`) e helpers de UI (`components.js`):

```bash
cd frontend
npm install
npm test
```

Fluxos que dependem de renderização/interação real de DOM continuam validados
manualmente no navegador.

## Tags de requisitos nos comentários

Comentários como `(C-01)`, `(NFR-04)`, `(FT-MINDSET-02)` referenciam um documento
de discovery/requisitos do curso que não está neste repositório. Ver
[`docs/RASTREABILIDADE.md`](docs/RASTREABILIDADE.md) para o que dá para inferir
sobre cada tag a partir do próprio código.
