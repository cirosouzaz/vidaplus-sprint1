# Checklist — Sprint 1 / Entrega 15-05

| Exigência | Status | Evidência no projeto |
|---|---:|---|
| Definição clara do escopo | Concluído | `README.md`, seção "Escopo do projeto" |
| Tema escolhido | Concluído | VidaPlus — Plataforma de Gerenciamento de Saúde Pessoal |
| Justificativa da stack tecnológica | Concluído | `README.md`, seção "Stack tecnológica e justificativa" |
| Mínimo de 15 casos de uso | Concluído | `docs/casos-de-uso.md`, UC-01 a UC-15 |
| Modelagem do banco de dados | Concluído | `docs/modelagem-banco.md` |
| Estrutura inicial do GitHub/repositório | Concluído | Pastas `backend/`, `frontend/`, `docs/` e arquivos de configuração |
| README com instruções de instalação | Concluído | `README.md`, seção "Instalação e execução" |
| Protótipo navegável do front-end | Concluído | `frontend/vidaplus-prototipo.html` e esqueleto React/Vite em `frontend/src` |
| Esqueleto funcional do back-end | Concluído | FastAPI em `backend/app/main.py` com rotas por módulo |
| Integração com API externa identificada | Concluído | OpenAI API documentada no `README.md` e rota `POST /api/v1/ai/analysis` |

## Observações de melhoria realizadas

- Os arquivos soltos foram reorganizados em uma estrutura compatível com o README.
- O back-end ganhou um esqueleto executável com FastAPI e rotas iniciais para autenticação, usuários, consultas, medicamentos, métricas, exames, alertas e IA.
- O front-end ganhou um esqueleto React/Vite simples, além do protótipo HTML navegável já existente.
- A documentação da entrega foi centralizada na pasta `docs/`.
