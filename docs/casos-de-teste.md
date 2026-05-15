# Casos de Teste — VidaPlus

> Cada caso de uso possui casos de teste documentados seguindo o padrão:  
> **ID · Objetivo · Pré-condições · Dados de Entrada · Passos · Resultado Esperado · Status**

---

## CT-01 — Cadastro de Usuário (UC-01)

### CT-01-01 — Cadastro com dados válidos
- **Objetivo:** Verificar que um novo usuário é criado com sucesso ao fornecer dados válidos.
- **Pré-condições:** E-mail não cadastrado no sistema.
- **Dados de entrada:** `nome="Ana Lima"`, `email="ana@email.com"`, `senha="Senha@123"`
- **Passos:** POST `/api/v1/auth/register` com o payload acima.
- **Resultado esperado:** HTTP 201; corpo com `id`, `email`, `status="pendente_verificacao"`; e-mail de confirmação enviado.
- **Status:** ⬜ A executar

### CT-01-02 — Cadastro com e-mail duplicado
- **Objetivo:** Verificar rejeição de e-mail já cadastrado.
- **Pré-condições:** `ana@email.com` já existe no banco.
- **Dados de entrada:** mesmo e-mail do CT-01-01.
- **Passos:** POST `/api/v1/auth/register` com e-mail duplicado.
- **Resultado esperado:** HTTP 409; mensagem `"E-mail já cadastrado."`.
- **Status:** ⬜ A executar

### CT-01-03 — Cadastro com senha fraca
- **Objetivo:** Verificar validação de força de senha.
- **Dados de entrada:** `senha="123456"`
- **Resultado esperado:** HTTP 422; erros de validação listando requisitos não atendidos.
- **Status:** ⬜ A executar

---

## CT-02 — Login com E-mail e Senha (UC-02)

### CT-02-01 — Login com credenciais válidas
- **Objetivo:** Verificar geração de tokens JWT no login bem-sucedido.
- **Pré-condições:** Conta ativa com `ana@email.com`.
- **Dados de entrada:** `email="ana@email.com"`, `senha="Senha@123"`
- **Passos:** POST `/api/v1/auth/login`
- **Resultado esperado:** HTTP 200; `access_token` e `refresh_token` no corpo; `token_type="bearer"`.
- **Status:** ⬜ A executar

### CT-02-02 — Login com senha incorreta
- **Dados de entrada:** `senha="SenhaErrada"`
- **Resultado esperado:** HTTP 401; `"E-mail ou senha inválidos"`.
- **Status:** ⬜ A executar

### CT-02-03 — Bloqueio após 5 tentativas falhas
- **Passos:** Realizar 5 chamadas com senha incorreta seguidas.
- **Resultado esperado:** Na 6ª tentativa, HTTP 429; mensagem de bloqueio temporário.
- **Status:** ⬜ A executar

---

## CT-03 — Registro de Consulta Médica (UC-05)

### CT-03-01 — Criar consulta passada
- **Dados de entrada:** `data="2024-01-15"`, `especialidade="Cardiologia"`, `medico_id=1`, `motivo="Check-up anual"`
- **Resultado esperado:** HTTP 201; `status="realizada"`; sem lembrete agendado.
- **Status:** ⬜ A executar

### CT-03-02 — Criar consulta futura gera lembrete
- **Dados de entrada:** data 48 horas no futuro.
- **Resultado esperado:** HTTP 201; `status="agendada"`; job de lembrete criado na fila.
- **Status:** ⬜ A executar

### CT-03-03 — Atualizar diagnóstico de consulta existente
- **Passos:** PUT `/api/v1/appointments/{id}` com `diagnostico="Hipertensão leve"`.
- **Resultado esperado:** HTTP 200; campo `diagnostico` atualizado; demais campos inalterados.
- **Status:** ⬜ A executar

### CT-03-04 — Deletar consulta
- **Passos:** DELETE `/api/v1/appointments/{id}` de consulta existente do usuário.
- **Resultado esperado:** HTTP 204; registro removido; lembrete cancelado (se existia).
- **Status:** ⬜ A executar

---

## CT-04 — Registro de Medicamentos (UC-06)

### CT-04-01 — Adicionar medicamento com frequência diária
- **Dados de entrada:** `nome="Losartana"`, `dosagem=50`, `unidade="mg"`, `frequencia="1x/dia"`, `horarios=["08:00"]`
- **Resultado esperado:** HTTP 201; 1 lembrete diário às 08:00 criado.
- **Status:** ⬜ A executar

### CT-04-02 — Confirmar dose tomada
- **Passos:** POST `/api/v1/medications/{id}/doses` com `status="tomou"`, `timestamp=agora`.
- **Resultado esperado:** HTTP 200; adesão registrada; taxa de adesão recalculada.
- **Status:** ⬜ A executar

### CT-04-03 — Data fim anterior à data início
- **Dados de entrada:** `data_inicio="2024-05-01"`, `data_fim="2024-04-01"`
- **Resultado esperado:** HTTP 422; erro de validação de datas.
- **Status:** ⬜ A executar

---

## CT-05 — Registro de Métricas (UC-07)

### CT-05-01 — Registrar pressão arterial normal
- **Dados de entrada:** `tipo="pressao_arterial"`, `valor_sistolica=120`, `valor_diastolica=80`
- **Resultado esperado:** HTTP 201; sem alerta gerado; `status_referencia="normal"`.
- **Status:** ⬜ A executar

### CT-05-02 — Registrar pressão alta gera alerta
- **Dados de entrada:** `valor_sistolica=160`, `valor_diastolica=100`
- **Resultado esperado:** HTTP 201; alerta criado com `nivel="atencao"`; notificação enviada.
- **Status:** ⬜ A executar

### CT-05-03 — Valor biologicamente impossível
- **Dados de entrada:** `valor_sistolica=500`
- **Resultado esperado:** HTTP 422; erro `"Valor fora do intervalo aceitável"`.
- **Status:** ⬜ A executar

### CT-05-04 — Listar métricas com filtro de período
- **Passos:** GET `/api/v1/metrics?tipo=peso&data_inicio=2024-01-01&data_fim=2024-03-31`
- **Resultado esperado:** HTTP 200; lista com apenas registros do período; ordenada por data desc.
- **Status:** ⬜ A executar

---

## CT-06 — Gerenciamento de Exames (UC-08)

### CT-06-01 — Upload de exame em PDF
- **Dados de entrada:** arquivo PDF de 2 MB, `tipo="laboratorio"`, `nome="Hemograma"`
- **Resultado esperado:** HTTP 201; `arquivo_url` preenchido; metadados salvos.
- **Status:** ⬜ A executar

### CT-06-02 — Rejeição de arquivo maior que 10 MB
- **Dados de entrada:** arquivo de 15 MB
- **Resultado esperado:** HTTP 413; mensagem de erro com limite informado.
- **Status:** ⬜ A executar

### CT-06-03 — Gerar link compartilhável temporário
- **Passos:** POST `/api/v1/exams/{id}/share`
- **Resultado esperado:** HTTP 200; `share_url` com validade de 24 h; link acessível sem autenticação.
- **Status:** ⬜ A executar

---

## CT-07 — Análise IA (UC-09)

### CT-07-01 — Gerar análise com dados suficientes
- **Pré-condições:** Usuário com 10+ dias de métricas registradas.
- **Resultado esperado:** HTTP 200; objeto com `resumo`, `pontos_atencao`, `sugestoes`; campo `disclaimer` presente.
- **Status:** ⬜ A executar

### CT-07-02 — Rejeição com dados insuficientes
- **Pré-condições:** Usuário com 3 dias de dados apenas.
- **Resultado esperado:** HTTP 422; mensagem orientando registrar mais dados.
- **Status:** ⬜ A executar

---

## CT-08 — Recuperação de Senha (UC-15)

### CT-08-01 — Solicitar redefinição com e-mail válido
- **Resultado esperado:** HTTP 200; resposta genérica (não revela existência do e-mail); e-mail enviado.
- **Status:** ⬜ A executar

### CT-08-02 — Token expirado
- **Pré-condições:** Token gerado há mais de 1 hora.
- **Resultado esperado:** HTTP 400; `"Link expirado. Solicite um novo."`.
- **Status:** ⬜ A executar

### CT-08-03 — Redefinição invalida sessões ativas
- **Pré-condições:** Usuário com 2 sessões ativas.
- **Passos:** Redefinir senha com token válido.
- **Resultado esperado:** HTTP 200; ambas as sessões anteriores invalidadas; nova senha funciona no login.
- **Status:** ⬜ A executar

---

## CT-09 — Testes E2E (Fluxos críticos — Playwright)

### CT-09-01 — Fluxo completo de cadastro e primeiro uso
- **Passos:**
  1. Navegar para `/register`
  2. Preencher e submeter formulário
  3. Verificar redirecionamento para tela de verificação
  4. Simular clique no link de e-mail
  5. Verificar redirecionamento ao dashboard com estado vazio
- **Resultado esperado:** Usuário chega ao dashboard; widgets de onboarding visíveis.
- **Status:** ⬜ A executar

### CT-09-02 — Fluxo de registro de métrica e visualização no gráfico
- **Passos:**
  1. Login
  2. Navegar a "Métricas" → "Adicionar"
  3. Registrar peso = 75 kg
  4. Verificar que o gráfico de tendência exibe o novo ponto
  5. Verificar atualização do widget no dashboard
- **Resultado esperado:** Ponto no gráfico visível; widget atualizado.
- **Status:** ⬜ A executar

---

## Legenda de Status

| Símbolo | Significado |
|---|---|
| ⬜ | A executar |
| ✅ | Aprovado |
| ❌ | Reprovado |
| ⏭ | Bloqueado (dependência) |
