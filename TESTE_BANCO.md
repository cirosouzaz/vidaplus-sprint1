# 🧪 Guia Completo para Testar o Banco de Dados

## ✅ Status Geral
- **Banco**: PostgreSQL 16 ✅
- **ORM**: SQLAlchemy 2.0 ✅
- **Migrações**: Alembic ✅
- **Modelos**: 12 modelos prontos ✅
- **Enums**: 7 enums definidos ✅

---

## 🚀 Teste 1: Verificar Instalação das Dependências

```bash
cd backend
pip install -r requirements.txt
```

✅ Deve instalar sem erros.

---

## 🚀 Teste 2: Iniciar o Banco com Docker

```bash
# Na raiz do projeto
docker-compose up -d

# Verificar se está rodando
docker-compose ps

# Ver logs do banco
docker-compose logs db
```

**Esperado:**
```
db     postgres:16-alpine    Up (healthy)
```

---

## 🚀 Teste 3: Conectar ao Banco (Terminal)

### Opção A: Com Docker Compose
```bash
docker-compose exec db psql -U postgres -d vidaplus
```

### Opção B: Localmente (se tiver psql instalado)
```bash
psql -U postgres -h localhost -d vidaplus -p 5432
```

**Credenciais padrão:**
- User: `postgres`
- Password: `postgres`
- Database: `vidaplus`
- Port: `5432`

**Dentro do psql, teste:**
```sql
-- Listar tabelas (deve estar vazio antes de rodar migrations)
\dt

-- Sair
\q
```

---

## 🚀 Teste 4: Rodar Migrations

```bash
cd backend

# Ver status atual
alembic current

# Aplicar todas as migrations
alembic upgrade head

# Verificar se funcionou
alembic current  # Deve mostrar a versão mais recente
```

**Esperado após migrations:**
```
Tabelas criadas:
- user
- oauth_account
- health_profile
- doctor
- appointment
- medication
- medication_dose
- health_metric
- exam
- alert
- user_preferences
- ai_report
```

---

## 🚀 Teste 5: Validar Modelos Python

```bash
cd backend
python validate_models.py
```

**Esperado:**
```
✓ Config loaded
✓ Database engine configured
✓ All 12 models imported successfully
✓ All 7 enums imported successfully
✓ PostgreSQL configured

✅ All validations passed!
```

---

## 🚀 Teste 6: Testar Conexão Python

Crie um arquivo `test_connection.py`:

```python
import asyncio
from app.core.database import engine
from sqlalchemy import text

async def test_connection():
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text('SELECT 1'))
            value = result.scalar()
            print(f"✅ Conexão bem-sucedida! Resultado: {value}")
    except Exception as e:
        print(f"❌ Erro na conexão: {e}")

asyncio.run(test_connection())
```

Rode:
```bash
cd backend
python test_connection.py
```

**Esperado:**
```
✅ Conexão bem-sucedida! Resultado: 1
```

---

## 🚀 Teste 7: Testar Query Simples

Crie um arquivo `test_query.py`:

```python
import asyncio
from app.core.database import async_session_maker
from app.models import User
from sqlalchemy import select

async def test_query():
    try:
        async with async_session_maker() as session:
            result = await session.execute(select(User))
            users = result.scalars().all()
            print(f"✅ Query funcionou! Usuários encontrados: {len(users)}")
    except Exception as e:
        print(f"❌ Erro na query: {e}")

asyncio.run(test_query())
```

Rode:
```bash
cd backend
python test_query.py
```

**Esperado:**
```
✅ Query funcionou! Usuários encontrados: 0
```

---

## 🚀 Teste 8: Testar Insert

Crie um arquivo `test_insert.py`:

```python
import asyncio
from datetime import datetime
from app.core.database import async_session_maker
from app.models import User

async def test_insert():
    try:
        async with async_session_maker() as session:
            new_user = User(
                email="teste@vidaplus.com",
                full_name="Teste User",
                password_hash="hashed_password",
                status="ativo"
            )
            session.add(new_user)
            await session.commit()
            print(f"✅ Insert bem-sucedido! ID: {new_user.id}")
    except Exception as e:
        print(f"❌ Erro no insert: {e}")

asyncio.run(test_insert())
```

Rode:
```bash
cd backend
python test_insert.py
```

---

## 🚀 Teste 9: Verificar Banco com SQL

```bash
docker-compose exec db psql -U postgres -d vidaplus

# Dentro do psql:
SELECT COUNT(*) FROM "user";
SELECT * FROM "user" LIMIT 5;
```

---

## 🚀 Teste 10: Rodar API

```bash
cd backend
python -m uvicorn app.main:app --reload
```

**Esperado:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

Acesse: http://localhost:8000/docs (Swagger UI)

---

## ✅ Checklist Final

- [ ] `pip install -r requirements.txt` ✅
- [ ] `docker-compose up -d` ✅
- [ ] Docker container `db` rodando e saudável ✅
- [ ] `alembic upgrade head` ✅
- [ ] `python validate_models.py` ✅
- [ ] `python test_connection.py` ✅
- [ ] Tabelas criadas no banco ✅
- [ ] Migrations aplicadas ✅
- [ ] API rodando em http://localhost:8000 ✅

---

## 🐛 Se Algo der Errado

### Erro: "connection refused"
```bash
# Verificar se banco está rodando
docker-compose logs db

# Reiniciar
docker-compose down
docker-compose up -d
```

### Erro: "database vidaplus does not exist"
```bash
# O banco já deve existir no docker-compose.yml
# Mas se precisar:
docker-compose exec db psql -U postgres -c "CREATE DATABASE vidaplus;"
```

### Erro: "password authentication failed"
```bash
# Verificar credenciais em docker-compose.yml
# Default: postgres/postgres
# Ou conferir .env
```

### Erro em migrations
```bash
# Ver histórico
alembic history

# Voltar uma versão
alembic downgrade -1

# Limpar e começar novamente
alembic downgrade base
alembic upgrade head
```

---

## 📚 Documentação Referenciada

- **DATABASE_COMPLETE.md** - Visão geral completa
- **docs/DATABASE_QUICKSTART.md** - Guia de setup
- **docs/DATABASE.md** - Referência de schema
- **docs/DATABASE_INDEX.md** - Detalhes de implementação

---

## 🎯 Próximos Passos

Após confirmar que o banco está funcionando:

1. ✅ Criar endpoints API
2. ✅ Implementar autenticação
3. ✅ Testes unitários
4. ✅ Testes de integração
5. ✅ Deploy em produção

---

**Last Updated**: 2026-05-21
