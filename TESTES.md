# Matriz de testes — EnvDoctor v1.0.0 (Protocolo MUSE ELITE)

Ambiente: Python 3.12.3, pytest em venv isolado, Linux. Execução: `python -m pytest -q` → **31 passed, 0 failed**.

| ID | Funcionalidade | Esperado | Procedimento | Obtido | Status |
|---|---|---|---|---|---|
| T-01 | Parse de .env básico | dict correto, sem erros | test_parse_basic | conforme | PASSOU |
| T-02 | Prefixo `export` | variável lida sem o prefixo | test_parse_export_prefix | conforme | PASSOU |
| T-03 | Linha sem `=` (inválida) | 1 erro registrado, sem crash | test_parse_invalid_line | conforme | PASSOU |
| T-04 | Nome de variável inválido | 1 erro registrado | test_parse_invalid_name | conforme | PASSOU |
| T-05 | Drift missing/extra | missing=[B], extra=[X] | test_compare_missing_and_extra | conforme | PASSOU |
| T-06 | Variável vazia | detectada em empty | test_compare_empty | conforme | PASSOU |
| T-07 | Placeholders | changeme/your-key-here detectados; valor real não | test_placeholder_detection | conforme | PASSOU |
| T-08 | Padrão token GitHub | rotulado, valor nunca exibido | test_secret_github_token_redacted_label | conforme | PASSOU |
| T-09 | Padrão AWS key | detectado | test_secret_aws_key | conforme | PASSOU |
| T-10 | Valor comum não é segredo | DEBUG=true não sinalizado | test_secret_normal_value_not_flagged | conforme | PASSOU |
| T-11 | Alta entropia em variável sensível | detectado | test_secret_high_entropy_sensitive_name | conforme (após corrigir massa de teste p/ ≥24 chars) | PASSOU |
| T-12 | Portas inválidas (0, 70000, texto) | FAIL sem crash | test_port_invalid | conforme | PASSOU |
| T-13 | Porta livre | PASS | test_port_free | conforme | PASSOU |
| T-14 | Porta em uso | WARN | test_port_in_use | conforme | PASSOU |
| T-15 | Checks de sistema | ao menos 1 PASS | test_system_checks_pass | conforme | PASSOU |
| T-16 | Check de disco | 1 resultado | test_disk_check | conforme | PASSOU |
| T-17 | Variável obrigatória ausente | check ENV-MISS-* gerado | test_env_missing_var | conforme | PASSOU |
| T-18 | Sem arquivos .env | SKIP, sem falso alarme | test_env_no_files_skips | conforme | PASSOU |
| T-19 | Segredo nunca aparece no relatório | valor ausente de detail/fix | test_env_secret_never_in_detail | conforme | PASSOU |
| T-20 | Projeto sem arquivos-base | avisos de README etc. | test_project_missing_files | conforme | PASSOU |
| T-21 | Diretório sem Git | WARN | test_git_not_repo | conforme | PASSOU |
| T-22 | Score e exit code | score 50, exit 2 c/ falha crítica | test_score_and_exit_code | conforme | PASSOU |
| T-23 | Relatório vazio | score 100, exit 0 | test_empty_report_score_100 | conforme | PASSOU |
| T-24 | JSON válido | summary.fail=1 | test_render_json_valid | conforme | PASSOU |
| T-25 | Texto contém a correção | fix presente | test_render_text_contains_fix | conforme | PASSOU |
| T-26 | HTML escapa injeção | `<script>` do alvo não executável | test_render_html_escapes | conforme | PASSOU |
| T-27 | CLI ports | exit 0/1 | test_cli_ports_free | conforme | PASSOU |
| T-28 | CLI env sem arquivos | exit 0 | test_cli_env_no_files | conforme | PASSOU |
| T-29 | Demo cria e diagnostica | exit 2 (falha crítica real do demo) | test_demo_creates_broken_project | conforme (expectativa corrigida de 1→2 na auditoria) | PASSOU |
| T-30 | Scan do próprio projeto | exit 0/1/2 sem crash | test_cli_scan_self | conforme | PASSOU |
| T-31 | Operação repetida (idempotência) | dois scans, mesmo exit code | test_repeated_scan_idempotent | conforme | PASSOU |

## Auditoria independente (resumo)
Revisão do próprio trabalho como auditor externo: (1) a massa do T-11 tinha 23 caracteres — abaixo do limiar documentado de 24 — corrigida a massa, não o limiar; (2) o T-29 esperava exit 1, mas variável obrigatória ausente é falha CRÍTICA por design (exit 2) — corrigida a expectativa e o comportamento confirmado correto; (3) conferido que nenhum formato de relatório (text/JSON/HTML) contém valores de segredo (T-19 + inspeção); (4) README × código: comandos, exit codes e contagem de testes conferidos contra a execução real. Nenhum defeito de código aberto; nenhum TODO/placeholder no código.
