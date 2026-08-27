# Rastreabilidade de requisitos citados no código

Vários comentários no código referenciam códigos curtos (`C-01`..`C-06`, `NFR-01`,
`NFR-04`, `FR-04`, `FT-MINDSET-02`) que presumivelmente remetem a um documento de
discovery/requisitos do curso — documento esse que não está neste repositório.

Este arquivo **não é a fonte oficial** desses códigos. É um mapeamento reverso:
o que dá para inferir olhando onde cada tag aparece no código, para que quem ler
o código não precise garimpar o significado sozinho. Se você tiver o documento
original do discovery, vale substituir as descrições abaixo pelas oficiais.

| Tag | Onde aparece | O que parece significar, pelo contexto |
|---|---|---|
| `C-01` | `ports/gateways.py`, `adapters/payment/mock_payment_gateway.py` | Pagamento fica retido em escrow mockado — nenhuma integração real com PSP (gateway de pagamento) |
| `C-02` | `ports/gateways.py`, `adapters/access/mock_access_gateway.py` | Liberação de acesso/portaria é simulada — nenhuma chamada real a um sistema de portaria física |
| `C-03` | `ports/security.py`, `adapters/security/hmac_identity_masker.py` | Dados pessoais (CPF, placa) nunca são armazenados em texto puro — mascarados via HMAC determinístico (para permitir busca/comparação, diferente do bcrypt salgado usado na senha) |
| `C-04` | `frontend/js/config.js` | Endereço da API (`API_BASE`) fica centralizado em um único arquivo, para facilitar trocar de localhost para um deploy real |
| `C-06` | `frontend/js/api.js` | Toda chamada `fetch` do frontend passa por um único módulo de serviço (`api.js`) — as views/páginas nunca chamam `fetch` diretamente |
| `FT-MINDSET-02` | `frontend/js/api.js` | Referência a alguma prática/técnica do "mindset" do curso associada à mesma regra de C-06 (camada de serviço única); significado exato não recuperável só pelo código |
| `FR-04` | `adapters/access/mock_access_gateway.py` | Requisito funcional relacionado ao fluxo de geração de acesso/código, incluindo o caminho de falha |
| `NFR-01` | `adapters/access/mock_access_gateway.py` | Requisito não-funcional relacionado a resiliência/tratamento determinístico de falha do gateway de acesso |
| `NFR-04` | `domain/use_cases/criar_reserva.py`, `adapters/db/models.py`, `adapters/db/sqlalchemy_repositories.py`, `tests/fakes.py`, `tests/integration/test_api_reservas.py` | Exclusividade de janela de reserva por vaga garantida via constraint real de banco (não só validação em código), inclusive sob concorrência |

`C-05` não aparece em nenhum comentário atual do código — não achamos onde/se foi
usado.
