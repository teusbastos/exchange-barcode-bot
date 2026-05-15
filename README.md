# 🔁 TrocasBarcodeBot

Um **bot de Telegram** desenvolvido em Python para registrar **trocas, retiradas e movimentacoes de produtos** usando codigos de barras e integracao com estoque.

> ⚠️ Este repositorio foi preparado para portfolio.  
> Tokens, planilhas reais, logs e dados operacionais nao estao incluidos.

---

## 🚀 O que o bot faz

- 🖼️ Le codigos de barras em imagens enviadas pelo Telegram
- 🔍 Consulta produtos antes de registrar a movimentacao
- 🔁 Registra trocas e retiradas de estoque
- 🧾 Atualiza historico em planilha Excel
- ✅ Permite concluir listas de movimentacao
- ↩️ Permite desfazer o ultimo item registrado
- 🔒 Controla acesso por autenticacao
- 🗄️ Integra com funcoes de consulta em **Firebird SQL**

---

## 🛠️ Tecnologias

- **Python 3**
- **python-telegram-bot**
- **Firebird SQL / fdb**
- **OpenCV**
- **pyzbar**
- **openpyxl**
- **python-dotenv**

---

## ⚙️ Como foi construido

- Fluxo conversacional para registrar codigo, quantidade e acao desejada
- Leitura de codigo de barras usando imagem processada com OpenCV
- Integracao com planilha para manter historico de trocas
- Uso de funcoes compartilhadas de consulta ao estoque
- Configuracao de token e senha por variaveis de ambiente

---

## 🔐 Observação sobre execução

Este projeto depende de configurações privadas, como tokens, credenciais, banco de dados, arquivos locais ou integrações da operação real.

Por segurança, esses dados não foram incluídos no repositório. O objetivo aqui é demonstrar a arquitetura, as tecnologias utilizadas e as soluções implementadas.

---

## ✨ Aprendizados do projeto

- Construcao de bot para processo operacional real
- Processamento de imagem para leitura de codigo de barras
- Integracao de Telegram, banco e Excel
- Controle de estado durante conversas com usuarios
- Cuidado com dados sensiveis em projetos de automacao

---

## 👨‍💻 Autor

Desenvolvido por **Mateus Bastos**  
🔗 [LinkedIn](https://www.linkedin.com/in/mateus-bastos-825572139/) | [GitHub](https://github.com/teusbastos)
