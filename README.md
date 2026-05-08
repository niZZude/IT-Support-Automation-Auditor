# 🖥️ IT Support Automation Auditor

Script Python para **diagnóstico completo e manutenção automática** de computadores Windows. Coleta métricas de saúde do sistema, testa conectividade de rede, limpa arquivos temporários e persiste todo o histórico em banco de dados SQLite para auditoria.

---

## ✨ Funcionalidades

| Módulo | O que faz |
|---|---|
| 🔍 **Diagnóstico de Sistema** | Coleta CPU (%), RAM em uso/disponível e espaço livre em disco em tempo real |
| 🌐 **Diagnóstico de Rede** | Identifica IP local e testa conectividade com internet via ping |
| 🧹 **Limpeza Automática** | Remove arquivos temporários do `%TEMP%` e reporta espaço liberado em MB |
| 🗄️ **Persistência SQLite** | Salva relatório completo a cada execução para histórico e auditoria |

---

## 🛠️ Tecnologias utilizadas

- **Python 3.7+**
- **psutil** — coleta de métricas de sistema (CPU, RAM, disco)
- **sqlite3** — banco de dados embutido para persistência de relatórios
- **subprocess / socket** — diagnóstico de rede
- **shutil / os** — limpeza de arquivos temporários

---

## 📦 Instalação e execução

```bash
# 1. Clone o repositório
git clone https://github.com/niZZude/IT-Support-Automation-Auditor.git
cd IT-Support-Automation-Auditor

# 2. Crie e ative o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows (PowerShell)

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute o script
python main.py
```

> ⚠️ Requer Windows. A limpeza de `%TEMP%` e o ping utilizam comandos nativos do sistema.

---

## 📊 Exemplo de saída

```
============================================================
IT SUPPORT - CHECK-UP COMPLETO DA MAQUINA
============================================================

SAUDE DO SISTEMA:
  Maquina: DESKTOP-ABC123
  CPU: 14.2%
  RAM em uso: 61%
  RAM disponivel: 6 GB
  Disco livre: 48 GB

DIAGNOSTICO DE REDE:
  IP Local: 192.168.1.105  OK
  Conectividade: OK - Internet conectada

LIMPEZA DE ARQUIVOS TEMPORARIOS:
  Processando...
  Status: Concluido
  Arquivos removidos: 134
  Espaco liberado: 287.43 MB

SALVANDO NO BANCO DE DADOS:
  Relatorio salvo com sucesso em 'suporte_tech.db'

============================================================
CHECK-UP CONCLUIDO!
============================================================
```

---

## 🗄️ Estrutura do banco de dados

O arquivo `suporte_tech.db` é criado automaticamente na primeira execução. Cada execução gera um registro na tabela `relatorios`:

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER | Chave primária (autoincremento) |
| `data` | TEXT | Data e hora da execução |
| `maquina` | TEXT | Nome do computador |
| `ip_local` | TEXT | Endereço IP da máquina |
| `cpu_uso` | TEXT | Percentual de CPU no momento |
| `ram_uso` | TEXT | Percentual de RAM em uso |
| `ram_disponivel` | TEXT | RAM livre em GB |
| `disco_livre` | TEXT | Espaço livre em disco em GB |
| `conectividade` | TEXT | "Conectado" ou "Desconectado" |
| `arquivos_removidos` | INTEGER | Quantidade de itens removidos |
| `tamanho_liberado_mb` | REAL | Espaço liberado em MB |
| `status_manutencao` | TEXT | "Concluido" ou "Parcial" |

---

## 📁 Estrutura do projeto

```
IT-Support-Automation-Auditor/
├── main.py            # Script principal com todas as funções
├── requirements.txt   # Dependências do projeto (psutil)
├── setup.ps1          # Script PowerShell para setup automatizado
├── .gitignore         # Arquivos ignorados pelo Git
└── suporte_tech.db    # Banco de dados gerado na execução (não versionado)
```

---

## 🧠 Arquitetura do código

O script é organizado em 5 funções independentes orquestradas pela função principal:

```
executar_checkup()
├── get_system_info()      → CPU, RAM, Disco
├── network_diagnostic()   → IP, Ping, Conectividade
├── limpar_temp()          → Limpeza de %TEMP%
└── save_to_db()           → Persistência SQLite
```

---

## 👤 Autor

**Eduardo Guther** — [@niZZude](https://github.com/niZZude)  
Estudante de Ciências da Computação | Estácio — Teresina, PI  
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Eduardo%20Guther-blue?logo=linkedin)](https://www.linkedin.com/in/eduardo-guther-8b8b0b3a6)
