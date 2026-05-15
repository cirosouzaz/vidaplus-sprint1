# Modelagem do Banco de Dados — VidaPlus

> **SGBD:** PostgreSQL 16  
> **ORM:** SQLAlchemy 2.0 (mapeamento declarativo com `Mapped[]`)  
> **Migrações:** Alembic  

---

## Diagrama ER (simplificado)

```
USERS ──1──< OAUTH_ACCOUNTS
      ──1──1 HEALTH_PROFILES
      ──1──< DOCTORS
      ──1──< APPOINTMENTS >──N── DOCTORS
      ──1──< MEDICATIONS ──1──< MEDICATION_DOSES
      ──1──< HEALTH_METRICS
      ──1──< EXAMS >──N── DOCTORS
      ──1──< ALERTS
      ──1──1 USER_PREFERENCES
      ──1──< AI_REPORTS
```

---

## Tabelas

### `users`
| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| id | INTEGER | PK, autoincrement | Identificador único |
| full_name | VARCHAR(150) | NOT NULL | Nome completo |
| email | VARCHAR(254) | UNIQUE, NOT NULL | E-mail de login |
| password_hash | VARCHAR(255) | nullable | NULL para contas OAuth |
| status | ENUM | NOT NULL | pendente_verificacao / ativo / suspenso |
| email_verified | BOOLEAN | default FALSE | Verificação por e-mail |
| failed_logins | INTEGER | default 0 | Tentativas falhas (bloqueio) |
| locked_until | TIMESTAMPTZ | nullable | Até quando a conta está bloqueada |
| created_at | TIMESTAMPTZ | server_default now() | Data de criação |
| updated_at | TIMESTAMPTZ | on_update now() | Última atualização |

### `oauth_accounts`
| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| id | INTEGER | PK | — |
| user_id | INTEGER | FK → users, CASCADE | — |
| provider | VARCHAR(50) | NOT NULL | "google" |
| provider_user_id | VARCHAR(255) | NOT NULL | ID do usuário no provedor |
| access_token | TEXT | nullable | Token OAuth armazenado |
| created_at | TIMESTAMPTZ | — | — |

*Índice único em (provider, provider_user_id)*

### `health_profiles`
| Coluna | Tipo | Descrição |
|---|---|---|
| id | INTEGER PK | — |
| user_id | INTEGER FK UNIQUE | Relação 1-para-1 com users |
| birth_date | VARCHAR(10) | ISO 8601 (YYYY-MM-DD) |
| sex | VARCHAR(10) | M / F / outro |
| height_cm | FLOAT | Altura em centímetros |
| blood_type | VARCHAR(5) | A+, O-, B+, etc. |
| allergies | TEXT | Texto livre |
| chronic_conditions | TEXT | Texto livre |
| health_plan | VARCHAR(200) | Operadora e número |
| updated_at | TIMESTAMPTZ | — |

### `doctors`
Armazena médicos vinculados ao usuário. Suporta soft delete via `is_active`.

### `appointments`
Consultas médicas. `status` automático baseado na data (agendada → realizada).  
Referência opcional ao doutor (SET NULL se doutor excluído).

### `medications`
`schedule_times` armazena JSON de horários: `["08:00", "20:00"]`.  
Relacionamento 1:N com `medication_doses` para rastrear adesão.

### `medication_doses`
Registro de cada dose individual: `scheduled_at`, `taken_at` e `status` (tomou / pulou / pendente).

### `health_metrics`
`value` = valor principal; `value2` = diastólica (só para pressão arterial).  
`ref_status` calculado na inserção e armazenado para performance de consulta.

### `exams`
Metadados + URL do arquivo no storage (S3/MinIO). Tipo: laboratório / imagem / funcional.

### `alerts`
Gerados automaticamente pelo scheduler. Nível: info / atenção / crítico.  
`source` + `source_id` identificam o objeto que originou o alerta.

### `user_preferences`
Relação 1-para-1. `dashboard_layout` armazena JSON do layout de widgets.

### `ai_reports`
Histórico de análises geradas pela OpenAI. Armazena `tokens_used` para controle de custos.

---

## Decisões de Design

1. **Soft delete nos médicos** (`is_active`) preserva integridade referencial de consultas e exames históricos.
2. **ENUM no banco** (não só na aplicação) para campos com conjunto fixo de valores, garantindo consistência mesmo com acessos diretos ao banco.
3. **TIMESTAMPTZ** em todos os campos de data/hora para suporte correto a fusos horários.
4. **Dados sensíveis em texto** (alergias, condições crônicas) sem criptografia na coluna por ora; em produção recomenda-se `pgcrypto` ou criptografia na camada de aplicação.
5. **JSON em colunas TEXT** (schedule_times, dashboard_layout, attention_points) para flexibilidade sem overhead de JSONB; migrar para JSONB se necessário indexar campos internos.
