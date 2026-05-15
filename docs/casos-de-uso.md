# Casos de Uso — VidaPlus

> Documentação dos casos de uso no padrão: Ator · Pré-condições · Fluxo Principal · Fluxos Alternativos · Pós-condições

---

## UC-01 — Cadastro de Usuário

**Ator principal:** Visitante (não autenticado)  
**Pré-condições:** O visitante acessa a página de cadastro e não possui conta ativa.

**Fluxo principal:**
1. Visitante preenche nome completo, e-mail e senha (mínimo 8 caracteres, 1 maiúscula, 1 número).
2. Sistema valida unicidade do e-mail e força da senha.
3. Sistema cria conta com status `pendente_verificacao`.
4. Sistema envia e-mail de confirmação com link de ativação (válido por 24 h).
5. Visitante clica no link; sistema ativa a conta e redireciona ao login.

**Fluxos alternativos:**
- **FA-01a** (e-mail já cadastrado): Sistema exibe mensagem "E-mail já cadastrado. Faça login ou recupere sua senha." Fluxo encerrado.
- **FA-01b** (senha fraca): Sistema destaca o campo com erros específicos. Retorna ao passo 1.
- **FA-01c** (link expirado): Sistema oferece reenvio do e-mail de confirmação.

**Pós-condições:** Conta ativa criada; perfil de saúde vazio pronto para preenchimento.

---

## UC-02 — Login com E-mail e Senha

**Ator principal:** Usuário registrado  
**Pré-condições:** Conta ativa no sistema.

**Fluxo principal:**
1. Usuário informa e-mail e senha.
2. Sistema valida credenciais via hash bcrypt.
3. Sistema gera par de tokens: `access_token` (15 min) e `refresh_token` (7 dias).
4. Usuário é redirecionado ao dashboard principal.

**Fluxos alternativos:**
- **FA-02a** (credenciais incorretas): Sistema exibe "E-mail ou senha inválidos" sem especificar qual campo está errado. Após 5 tentativas em 15 min, conta é bloqueada temporariamente por 30 min.
- **FA-02b** (conta não verificada): Sistema exibe aviso e oferece reenvio de e-mail.

**Pós-condições:** Sessão JWT ativa; log de acesso registrado com IP e timestamp.

---

## UC-03 — Login Social com Google (OAuth2)

**Ator principal:** Visitante  
**Pré-condições:** Conta Google válida; aplicativo autorizado no Google Cloud Console.

**Fluxo principal:**
1. Usuário clica em "Entrar com Google".
2. Sistema redireciona ao fluxo OAuth2 do Google.
3. Usuário consente com os escopos `profile` e `email`.
4. Google retorna `authorization_code`; sistema troca pelo `id_token`.
5. Sistema verifica e-mail: se novo, cria conta automática; se existente, autentica.
6. Usuário é redirecionado ao dashboard.

**Fluxos alternativos:**
- **FA-03a** (usuário cancela consentimento): Retorna à tela de login com aviso.
- **FA-03b** (e-mail Google já associado a conta local): Sistema vincula as contas e autentica.

**Pós-condições:** Sessão JWT ativa; conta criada ou vinculada ao provedor Google.

---

## UC-04 — Gerenciamento de Perfil de Saúde

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa.

**Fluxo principal:**
1. Usuário acessa "Meu Perfil".
2. Sistema exibe dados atuais: data de nascimento, sexo biológico, altura, tipo sanguíneo, alergias, condições crônicas, plano de saúde.
3. Usuário edita campos desejados e confirma.
4. Sistema valida e persiste alterações.
5. Sistema exibe mensagem de sucesso e atualiza a interface.

**Fluxos alternativos:**
- **FA-04a** (data de nascimento futura): Sistema rejeita com validação inline.
- **FA-04b** (cancelamento): Sistema descarta mudanças sem persistir.

**Pós-condições:** Perfil atualizado; dados usados para personalizar alertas e relatórios.

---

## UC-05 — Registro de Consulta Médica

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa; pelo menos um médico cadastrado (ou criação inline).

**Fluxo principal:**
1. Usuário acessa "Consultas" e clica em "Nova Consulta".
2. Sistema exibe formulário com: data/hora, especialidade, médico (seleção ou criação), local, motivo, diagnóstico, observações, próximo retorno.
3. Usuário preenche e salva.
4. Sistema cria registro com status `realizada` ou `agendada` conforme data.
5. Se data futura: sistema agenda lembrete por e-mail/push (via integração de notificação).

**Fluxos alternativos:**
- **FA-05a** (data futura sem horário): Sistema alerta que horário é obrigatório para agendamentos futuros.
- **FA-05b** (médico novo): Formulário inline para cadastrar nome, CRM, especialidade.

**Pós-condições:** Consulta registrada; lembrete agendado (se aplicável); timeline do usuário atualizada.

---

## UC-06 — Registro e Controle de Medicamentos

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa.

**Fluxo principal:**
1. Usuário acessa "Medicamentos" e clica em "Adicionar".
2. Preenche: nome do medicamento, dosagem, unidade (mg, ml, comprimido), frequência (diária, x vezes/dia, semanal), horários, data de início e fim (opcional), prescritor, instruções especiais.
3. Sistema salva e gera agenda de lembretes.
4. Em cada horário configurado, sistema dispara notificação push/e-mail.
5. Usuário confirma ou pula a dose; sistema registra histórico de adesão.

**Fluxos alternativos:**
- **FA-06a** (medicamento já cadastrado com mesmo nome): Sistema alerta e sugere edição do existente.
- **FA-06b** (data fim anterior à data início): Validação inline impede salvar.
- **FA-06c** (usuário pula dose): Sistema registra `pulou` e pergunta o motivo (opcional).

**Pós-condições:** Medicamento ativo na lista; histórico de adesão iniciado; lembretes agendados.

---

## UC-07 — Registro de Métricas de Saúde

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa; tipo de métrica selecionado.

**Fluxo principal:**
1. Usuário acessa "Métricas" e escolhe o tipo: pressão arterial, peso, glicemia, frequência cardíaca, saturação O₂, temperatura, IMC (calculado).
2. Insere valor(es), unidade e timestamp (padrão: agora).
3. Sistema valida faixa de referência: se valor fora do esperado, exibe alerta colorido.
4. Registro salvo; gráfico de tendência atualizado em tempo real.
5. Se 3 leituras consecutivas fora do intervalo: sistema dispara alerta e sugere consulta médica.

**Fluxos alternativos:**
- **FA-07a** (valor biologicamente impossível, ex: pressão 500/0): Validação bloqueia o registro com mensagem de erro.
- **FA-07b** (sem dados históricos): Gráfico exibe estado vazio com orientação para registrar mais leituras.

**Pós-condições:** Métrica salva; gráfico atualizado; alertas gerados se necessário.

---

## UC-08 — Gerenciamento de Exames

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa.

**Fluxo principal:**
1. Usuário acessa "Exames" e clica em "Adicionar Exame".
2. Preenche: tipo (laboratório, imagem, funcional), nome, data de realização, laboratório/clínica, médico solicitante, resultado (texto ou upload de PDF/imagem ≤ 10 MB), observações.
3. Sistema salva os dados e indexa o arquivo para busca futura.
4. Usuário pode visualizar, baixar ou compartilhar (link temporário de 24 h) o arquivo.
5. Usuário pode registrar data de retorno para apresentar resultado.

**Fluxos alternativos:**
- **FA-08a** (arquivo > 10 MB): Sistema rejeita com instrução para compactar o arquivo.
- **FA-08b** (formato não suportado): Sistema aceita apenas PDF, JPG, PNG, HEIC.
- **FA-08c** (exclusão): Confirmação obrigatória; arquivo removido do storage.

**Pós-condições:** Exame salvo com arquivo (se enviado); disponível para histórico e compartilhamento.

---

## UC-09 — Análise de Saúde com IA (OpenAI)

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa; ao menos 7 dias de dados registrados (métricas ou medicamentos).

**Fluxo principal:**
1. Usuário acessa "Análise IA" e clica em "Gerar Relatório".
2. Sistema coleta dados anonimizados: últimas métricas, histórico de adesão, consultas recentes.
3. Sistema monta prompt estruturado e envia à API GPT-4o com temperatura 0.3 (respostas conservadoras).
4. IA retorna: resumo do período, pontos de atenção, tendências, sugestões de bem-estar (hidratação, sono, atividade física).
5. Sistema exibe resultado formatado com disclaimer: "Esta análise não substitui avaliação médica profissional."
6. Usuário pode salvar o relatório em PDF ou compartilhar com médico via link.

**Fluxos alternativos:**
- **FA-09a** (dados insuficientes): Sistema exibe orientação para registrar mais dados antes de gerar análise.
- **FA-09b** (API OpenAI indisponível): Sistema retorna erro amigável e sugere tentar novamente em alguns minutos.
- **FA-09c** (limite de tokens excedido): Sistema resume automaticamente os dados mais antigos.

**Pós-condições:** Relatório gerado e armazenado no histórico; crédito de uso consumido.

---

## UC-10 — Dashboard Personalizado

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa.

**Fluxo principal:**
1. Ao fazer login, sistema exibe dashboard com widgets configuráveis.
2. Widgets padrão: próximas consultas, medicamentos do dia, última métrica registrada, gráfico de tendência (7 dias), alertas pendentes.
3. Usuário pode arrastar e reposicionar widgets, adicionar/remover widgets disponíveis.
4. Configuração de layout salva por usuário no banco de dados.

**Fluxos alternativos:**
- **FA-10a** (nenhum dado registrado): Widgets exibem onboarding interativo sugerindo primeiras ações.

**Pós-condições:** Layout persistido; dados do dashboard atualizados em tempo real via polling (30 s).

---

## UC-11 — Cadastro e Gerenciamento de Médicos

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa.

**Fluxo principal:**
1. Usuário acessa "Meus Médicos" e clica em "Adicionar Médico".
2. Preenche: nome completo, CRM, especialidade, telefone, e-mail (opcional), endereço do consultório, observações.
3. Sistema salva e exibe o médico na lista vinculada ao usuário.
4. Médico fica disponível para seleção em consultas e prescrições.
5. Usuário pode editar ou arquivar (soft delete) o médico a qualquer momento.

**Fluxos alternativos:**
- **FA-11a** (CRM duplicado para o mesmo usuário): Sistema pergunta se deseja atualizar o cadastro existente.

**Pós-condições:** Médico vinculado ao perfil; disponível para uso em outros módulos.

---

## UC-12 — Sistema de Alertas e Notificações

**Ator principal:** Sistema (automático) / Usuário autenticado  
**Pré-condições:** Usuário com dados registrados; preferências de notificação configuradas.

**Fluxo principal:**
1. Scheduler verifica a cada 5 minutos: consultas nas próximas 24 h, medicamentos não confirmados no horário, métricas fora do intervalo de referência, exames com data de retorno próxima.
2. Para cada alerta identificado, sistema cria registro na tabela `alertas`.
3. Sistema envia notificação por e-mail e/ou push (conforme preferência do usuário).
4. Usuário acessa central de alertas, vê histórico e pode marcar alertas como lidos.
5. Alertas críticos (ex: pressão muito alta) são sinalizados com cor vermelha e ícone de urgência.

**Fluxos alternativos:**
- **FA-12a** (notificações desativadas pelo usuário): Sistema apenas registra na central interna, sem envio externo.

**Pós-condições:** Alertas registrados e enviados; histórico disponível para auditoria.

---

## UC-13 — Relatório de Histórico de Saúde

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa; dados registrados no período.

**Fluxo principal:**
1. Usuário acessa "Relatórios" e define período (data início/fim), tipo (consultas, métricas, medicamentos, geral) e formato (PDF ou CSV).
2. Sistema agrega dados do período selecionado.
3. Sistema gera relatório com tabelas, gráficos de tendência e resumo textual.
4. Arquivo disponibilizado para download imediato.
5. Relatório também salvo no histórico de relatórios gerados.

**Fluxos alternativos:**
- **FA-13a** (sem dados no período): Sistema informa e sugere ampliar o intervalo.
- **FA-13b** (período > 2 anos): Sistema processa de forma assíncrona e notifica por e-mail quando pronto.

**Pós-condições:** Relatório gerado e disponível para download; registro salvo no histórico.

---

## UC-14 — Configuração de Preferências do Usuário

**Ator principal:** Usuário autenticado  
**Pré-condições:** Sessão ativa.

**Fluxo principal:**
1. Usuário acessa "Configurações".
2. Sistema exibe abas: Notificações, Privacidade, Unidades de Medida, Tema (claro/escuro/sistema), Idioma, Conta.
3. Usuário ajusta preferências desejadas.
4. Sistema persiste as configurações em tempo real (auto-save com debounce de 500 ms).
5. Alterações de e-mail ou senha requerem confirmação da senha atual.

**Fluxos alternativos:**
- **FA-14a** (novo e-mail já cadastrado): Sistema rejeita a alteração.
- **FA-14b** (exclusão de conta): Fluxo separado de confirmação com digitação de senha e e-mail de confirmação final; dados removidos em 30 dias (LGPD).

**Pós-condições:** Preferências persistidas; interface atualizada imediatamente.

---

## UC-15 — Recuperação de Senha

**Ator principal:** Usuário registrado  
**Pré-condições:** Conta ativa com e-mail verificado.

**Fluxo principal:**
1. Usuário clica em "Esqueci minha senha" na tela de login.
2. Informa o e-mail cadastrado.
3. Sistema verifica a existência da conta (sem revelar se o e-mail existe ou não para evitar enumeração).
4. Sistema envia e-mail com link de redefinição (token criptográfico, válido por 1 hora, uso único).
5. Usuário clica no link, define nova senha (validações aplicadas).
6. Sistema invalida o token, atualiza o hash da senha e encerra todas as sessões ativas.
7. Usuário redirecionado ao login com mensagem de sucesso.

**Fluxos alternativos:**
- **FA-15a** (token expirado): Sistema exibe mensagem e oferece novo envio.
- **FA-15b** (token já usado): Sistema rejeita e orienta o usuário a solicitar novo link.
- **FA-15c** (conta via OAuth sem senha): Sistema informa que a conta usa login social e não possui senha.

**Pós-condições:** Senha atualizada; todas as sessões antigas invalidadas; log de segurança registrado.

---

## Resumo dos Casos de Uso

| ID | Nome | Módulo | Ator |
|---|---|---|---|
| UC-01 | Cadastro de Usuário | Autenticação | Visitante |
| UC-02 | Login com E-mail e Senha | Autenticação | Usuário |
| UC-03 | Login Social com Google | Autenticação | Visitante |
| UC-04 | Gerenciamento de Perfil de Saúde | Perfil | Usuário |
| UC-05 | Registro de Consulta Médica | Consultas | Usuário |
| UC-06 | Registro e Controle de Medicamentos | Medicamentos | Usuário |
| UC-07 | Registro de Métricas de Saúde | Métricas | Usuário |
| UC-08 | Gerenciamento de Exames | Exames | Usuário |
| UC-09 | Análise de Saúde com IA | IA / OpenAI | Usuário |
| UC-10 | Dashboard Personalizado | Dashboard | Usuário |
| UC-11 | Cadastro e Gerenciamento de Médicos | Médicos | Usuário |
| UC-12 | Sistema de Alertas e Notificações | Alertas | Sistema |
| UC-13 | Relatório de Histórico de Saúde | Relatórios | Usuário |
| UC-14 | Configuração de Preferências | Configurações | Usuário |
| UC-15 | Recuperação de Senha | Autenticação | Usuário |
