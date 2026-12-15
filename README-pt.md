# 🩺 EnvDoctor (Português)

**Diagnostique seu ambiente de desenvolvimento em segundos.**

O EnvDoctor encontra — localmente, sem imprimir segredos e sem nenhuma dependência — os problemas que custam horas: variável faltando no `.env`, placeholder nunca trocado, porta ocupada, Git desatualizado e chave de API real em arquivo fora do `.gitignore`.

```bash
pip install .
envdoctor scan .        # diagnóstico completo
envdoctor env .         # só o .env
envdoctor demo          # projeto de demonstração quebrado, diagnosticado ao vivo
```

Códigos de saída: `0` saudável · `1` avisos/falhas · `2` falha crítica. Documentação completa em inglês no [README.md](README.md), guia em [docs/USAGE.md](docs/USAGE.md) e matriz de testes em [TESTES.md](TESTES.md).

Licença MIT © Marcelo Sampaio Rego.
