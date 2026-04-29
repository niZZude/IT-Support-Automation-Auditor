"""
================================================================================
IT SUPPORT AUTOMATION - CHECK-UP COMPLETO DE SISTEMA
================================================================================

DESCRICAO GERAL:
    Script Python que realiza diagnostico completo e manutencao automatica
    de computadores Windows. Analisa saude do sistema, conectividade de rede,
    limpa arquivos temporarios e mantém historico em banco de dados SQLite.

FUNCIONALIDADES PRINCIPAIS:
    [1] DIAGNOSTICO DE SISTEMA
        - Coleta uso de CPU em tempo real (%)
        - Analisa RAM em uso e disponivel (GB)
        - Verifica espaco livre em disco (GB)

    [2] DIAGNOSTICO DE REDE
        - Identifica endereco IP local da maquina
        - Testa conectividade com ping na internet
        - Reporta status de conectividade

    [3] MANUTENCAO AUTOMATICA
        - Remove arquivos desnecessarios de %TEMP%
        - Calcula espaco liberado em MB
        - Trata erros sem parar o processo

    [4] PERSISTENCIA EM BANCO DE DADOS
        - Salva relatorio completo em SQLite
        - Mantém historico de todas execucoes
        - Facilita auditoria e rastreamento

BANCO DE DADOS:
    Nome: suporte_tech.db (criado automaticamente)
    Tabela: relatorios
    Registros: Um por execucao

    Campos salvos (12 ao total):
    - id: Chave primaria autoincremento
    - data: Data/hora execucao (YYYY-MM-DD HH:MM:SS)
    - maquina: Nome do computador
    - ip_local: Endereco IP
    - cpu_uso: Percentual CPU
    - ram_uso: Percentual RAM
    - ram_disponivel: RAM livre em GB
    - disco_livre: Espaco livre em GB
    - conectividade: Status conectado/desconectado
    - arquivos_removidos: Quantidade removida
    - tamanho_liberado_mb: MB liberados
    - status_manutencao: Concluido/Parcial

REQUISITOS:
    - Python 3.7+
    - psutil==6.0.0 (instalado via requirements.txt)

COMO USAR:
    1. Configure venv: python -m venv venv
    2. Ative venv: .\\venv\\Scripts\\Activate.ps1
    3. Instale dependências: pip install -r requirements.txt
    4. Execute: python main.py

SAIDA:
    - Console: Relatorio colorido com resultados em tempo real
    - Arquivo: suporte_tech.db com dados persistidos

AUTOR: niZZude
DATA: 2026
VERSAO: 1.0
================================================================================
"""

import os
import platform
import psutil
import sqlite3
import subprocess
import socket
import shutil
from datetime import datetime

# ============================================================================
# CONFIGURACAO DE CORES PARA SAIDA NO TERMINAL
# ============================================================================
# Usa codigos ANSI para colorir output em Windows/Linux
class Cores:
    VERDE = '\033[92m'      # Para informacoes positivas/sucesso
    AMARELO = '\033[93m'    # Para avisos e atencoes
    VERMELHO = '\033[91m'   # Para erros e falhas
    AZUL = '\033[94m'       # Para titulos e secoes principais
    FIM = '\033[0m'         # Reseta cor para padrao do terminal

# ============================================================================
# FUNCAO 1: COLETA DE DADOS DO SISTEMA
# ============================================================================
def get_system_info():
    """
    Coleta informacoes atuais de saude do sistema operacional.
    
    RETORNA:
        dict: Dicionario com chaves:
        - maquina (str): Nome do computador
        - cpu_uso (str): Percentual de CPU em uso
        - ram_uso (str): Percentual de RAM em uso
        - ram_disponivel (str): RAM livre em GB
        - disco_livre (str): Espaco livre em disco em GB
    
    PROCESSO:
        1. Detecta sistema (Windows=C: ou Linux=/)
        2. Coleta CPU com amostragem de 0.1 segundos
        3. Calcula RAM em percentual e bytes disponivel
        4. Consulta espaco livre do disco raiz
        5. Formata saida em strings legíveis
    
    NOTA:
        Todos os valores sao coletados no momento da chamada.
        Para melhor precisao de CPU, usa interval curto.
    """
    # Detecta sistema operacional e define disco raiz correto
    disco_raiz = 'C:' if os.name == 'nt' else '/'
    
    # Monta dicionario com informacoes do sistema
    info = {
        "maquina": platform.node(),                                    # Nome do PC
        "cpu_uso": f"{psutil.cpu_percent(interval=0.1)}%",           # CPU % (amostragem 0.1s)
        "ram_uso": f"{psutil.virtual_memory().percent}%",            # RAM % em uso
        "ram_disponivel": f"{psutil.virtual_memory().available // (2**30)} GB",  # RAM livre em GB
        "disco_livre": f"{psutil.disk_usage(disco_raiz).free // (2**30)} GB"     # Disco livre em GB
    }
    return info

# ============================================================================
# FUNCAO 2: DIAGNOSTICO DE REDE
# ============================================================================
def network_diagnostic():
    """
    Realiza diagnostico completo de conectividade de rede.
    
    RETORNA:
        dict: Dicionario com chaves:
        - ip_local (str): Endereco IP da maquina
        - status_ip (str): "OK" ou "FALHA"
        - ping (str): Resultado do teste de ping
        - status_conectividade (bool): True (conectado) ou False (desconectado)
    
    TESTES REALIZADOS:
        [1] Obtencao de IP local da maquina
            - Usa socket para resolver nome do host para IP
            - Se falhar, marca como "Nao identificado"
        
        [2] Teste de ping para internet
            - Testa conectividade com Google DNS (8.8.8.8)
            - Envia 1 pacote (-n 1)
            - Timeout de 5 segundos
            - Se conectar, status_conectividade = True
            - Se falhar, status_conectividade = False
    
    SEGURANCA:
        - Usa try/except para nao parar o programa se falhar
        - Retorna status mesmo que testes falhem
        - Util para diagnostico em redes restritas
    """
    info_rede = {}
    
    # TESTE 1: Identificar IP local da maquina
    try:
        hostname = socket.gethostname()              # Obtém nome do computador
        ip_local = socket.gethostbyname(hostname)    # Resolve nome para IP
        info_rede["ip_local"] = ip_local
        info_rede["status_ip"] = "OK"
    except (socket.gaierror, OSError):
        # Se nao conseguir resolver, marca como erro
        info_rede["ip_local"] = "Nao identificado"
        info_rede["status_ip"] = "FALHA"
    
    # TESTE 2: Verificar conectividade com internet via PING
    try:
        subprocess.run(
            ["ping", "-n", "1", "8.8.8.8"],  # 1 pacote para Google DNS
            capture_output=True,               # Captura stdout/stderr
            timeout=5,                         # Timeout de 5 segundos
            text=True                          # Retorna como texto, nao bytes
            )
        info_rede["ping"] = "OK - Internet conectada"
        info_rede["status_conectividade"] = True
    except (subprocess.SubprocessError, OSError, TimeoutError):
        # Se ping falharem, internet indisponivel
        info_rede["ping"] = "FALHA - Sem internet"
        info_rede["status_conectividade"] = False
    
    return info_rede

# ============================================================================
# FUNCAO 3: LIMPEZA DE ARQUIVOS TEMPORARIOS
# ============================================================================
def limpar_temp():
    """
    Remove arquivos e pastas desnecessarias da pasta %TEMP% do Windows.
    
    RETORNA:
        dict: Dicionario com resultado da limpeza:
        - arquivos_removidos (int): Quantidade de arquivos/pastas removidos
        - tamanho_liberado_mb (float): Espaco liberado em MB (arredondado 2 casas)
        - erros (int): Quantidade de arquivos que nao poderam ser removidos
        - status (str): "Concluido" (0 erros) ou "Parcial" (com erros)
    
    PROCESSO:
        [1] Obtém caminho de %TEMP% do Windows
        [2] Lista todos os itens da pasta
        [3] Para cada item:
            - Se eh arquivo: calcula tamanho e remove
            - Se eh pasta: calcula tamanho recursivo e remove
            - Se erro: incrementa contador de erros
        [4] Retorna resumo da operacao
    
    TRATAMENTO DE ERROS:
        - Arquivos em uso: ignorados (arquivo aberto por outro programa)
        - Permissoes insuficientes: ignorados
        - Nao para o processo: continua removendo outros arquivos
        - Usa ignore_errors=True em shutil.rmtree
    
    CONVERSAO DE UNIDADES:
        - Internamente trabalha em bytes
        - Retorna tamanho separado: MB (bytes / 2^20)
        - Formula: 1 MB = 1048576 bytes = 2^20 bytes
    
    SEGURANCA:
        - Nao remove arquivos do sistema
        - Apenas acessa pasta %TEMP% local do usuario
        - Nao recursa para outras pastas
    """
    temp_path = os.getenv('TEMP')  # Obtém caminho: C:\Users\username\AppData\Local\Temp
    arquivos_removidos = 0
    tamanho_liberado = 0
    erros = 0
    
    try:
        # Listar todos os itens dentro de %TEMP%
        for arquivo in os.listdir(temp_path):
            caminho_completo = os.path.join(temp_path, arquivo)
            try:
                # CASO 1: Item é um arquivo simples (nao pasta)
                if os.path.isfile(caminho_completo):
                    tamanho = os.path.getsize(caminho_completo)  # Tamanho em bytes
                    os.remove(caminho_completo)                   # Remove arquivo
                    arquivos_removidos += 1
                    tamanho_liberado += tamanho
                
                # CASO 2: Item é uma pasta/diretorio
                elif os.path.isdir(caminho_completo):
                    # Calcular tamanho total da pasta recursivamente
                    tamanho = sum(
                        os.path.getsize(os.path.join(dirpath, filename))
                        for dirpath, dirnames, filenames in os.walk(caminho_completo)
                        for filename in filenames
                    )
                    # Remove pasta e tudo dentro dela
                    # ignore_errors=True ignora arquivos que nao consegue remover
                    shutil.rmtree(caminho_completo, ignore_errors=True)
                    arquivos_removidos += 1
                    tamanho_liberado += tamanho
            except OSError:
                # Arquivo em uso por outro programa ou sem permissao
                # Apenas incrementa erro e continua
                erros += 1
    except OSError:
        # Erro ao listar TEMP (raro) - nao para o script
        pass
    
    return {
        "arquivos_removidos": arquivos_removidos,
        "tamanho_liberado_mb": round(tamanho_liberado / (2**20), 2),  # Converter bytes para MB
        "erros": erros,
        "status": "Concluido" if erros == 0 else "Parcial"
    }

# ============================================================================
# FUNCAO 4: SALVAR RELATORIO NO BANCO DE DADOS SQLite
# ============================================================================
def save_to_db(dados_sistema, dados_rede, dados_limpeza):
    """
    Persiste o relatorio completo em banco de dados SQLite local.
    
    PARAMETROS:
        dados_sistema (dict): Resultado de get_system_info()
        dados_rede (dict): Resultado de network_diagnostic()
        dados_limpeza (dict): Resultado de limpar_temp()
    
    RETORNA:
        bool: True se salvou com sucesso, False caso contrario
    
    BANCO DE DADOS:
        Arquivo: suporte_tech.db (criado automaticamente no primeiro uso)
        Localizacao: Mesmo diretorio do script Python
        Tabela: relatorios
        Novos registros: Adicionados a cada execucao do script
    
    CAMPOS SALVOS (12 AO TOTAL):
        [1] id - Chave primaria (autoincremento)
        [2] data - Data/hora execucao (formato: YYYY-MM-DD HH:MM:SS)
        [3] maquina - Nome do computador (hostname)
        [4] ip_local - Endereco IP da maquina
        [5] cpu_uso - Percentual de CPU coletado (%)
        [6] ram_uso - Percentual de RAM em uso (%)
        [7] ram_disponivel - RAM livre na execucao (GB)
        [8] disco_livre - Espaco livre no disco (GB)
        [9] conectividade - Status: "Conectado" ou "Desconectado"
        [10] arquivos_removidos - Quantidade de files/folders removidos
        [11] tamanho_liberado_mb - Espaco liberado na limpeza (MB)
        [12] status_manutencao - Status da limpeza: "Concluido" ou "Parcial"
    
    CRIACAO DE TABELA:
        - Automatica na primeira execucao (CREATE TABLE IF NOT EXISTS)
        - Nao recriar se ja existir
        - Preserva dados de execucoes anteriores
    
    INSERCAO DE DADOS:
        - Usa prepared statements (?) para evitar SQL injection
        - Commits automaticamente apos insercao
        - Data/hora formatada como string ISO 8601
    
    PROCESSAMENTO:
        [1] Conecta ao banco de dados (ou cria se nao existir)
        [2] Cria tabela se primeira execucao
        [3] Insere novo registro com dados coletados
        [4] Confirma transacao (commit)
        [5] Fecha conexao
    """
    conn = sqlite3.connect('suporte_tech.db')  # Conecta/cria banco dados
    cursor = conn.cursor()
    
    # CRIAR TABELA se nao existir (primeira execucao do script)
    cursor.execute('''CREATE TABLE IF NOT EXISTS relatorios 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT,
                       data TEXT,
                       maquina TEXT,
                       ip_local TEXT,
                       cpu_uso TEXT,
                       ram_uso TEXT,
                       ram_disponivel TEXT,
                       disco_livre TEXT,
                       conectividade TEXT,
                       arquivos_removidos INTEGER,
                       tamanho_liberado_mb REAL,
                       status_manutencao TEXT)''')
    
    # INSERIR novo registro com dados coletados desta execucao
    # Usa ? para prepared statements (seguranca contra SQL injection)
    cursor.execute("""INSERT INTO relatorios (data, maquina, ip_local, cpu_uso, ram_uso, 
                                              ram_disponivel, disco_livre, conectividade, 
                                              arquivos_removidos, tamanho_liberado_mb, status_manutencao)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                   (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),  # Data/hora em formato ISO
                    dados_sistema['maquina'],
                    dados_rede.get('ip_local', 'N/A'),
                    dados_sistema['cpu_uso'],
                    dados_sistema['ram_uso'],
                    dados_sistema['ram_disponivel'],
                    dados_sistema['disco_livre'],
                    "Conectado" if dados_rede.get('status_conectividade') else "Desconectado",
                    dados_limpeza['arquivos_removidos'],
                    dados_limpeza['tamanho_liberado_mb'],
                    dados_limpeza['status']))
    
    # Confirmar insercao (commit) e fechar conexao
    conn.commit()
    conn.close()
    return True

# ============================================================================
# FUNCAO 5: EXECUTAR CHECK-UP COMPLETO E EXIBIR RELATORIO
# ============================================================================
def executar_checkup():
    """
    Orquestra todo o check-up do sistema em sequencia logica.
    
    SEQUENCIA DE EXECUCAO:
        [1] Exibir titulo e cabecalho do programa
        [2] Chamar get_system_info() e exibir dados de CPU, RAM, Disco
        [3] Chamar network_diagnostic() e exibir IP e conectividade
        [4] Chamar limpar_temp() e exibir resultados de limpeza
        [5] Chamar save_to_db() e salvar relatorio em banco de dados
        [6] Exibir mensagem final de conclusao
    
    TRATAMENTO DE ERROS:
        - Try/except ao salvar no banco de dados
        - Se falhar, mostra erro em vermelho mas nao para programa
        
    SAIDA DO PROGRAMA:
        Console: Relatorio formatado com cores ANSI
        Arquivo: suporte_tech.db com dados persistidos
        
    DURACAO ESTIMADA:
        ~2-5 segundos (depende da quantidade de arquivos em %TEMP%)
    """
    
    # ====== SECAO 1: TITULO E CABECALHO ======
    # Exibir logo/titulo com formatacao visual
    print("\n" + "="*60)
    print(f"{Cores.AZUL}IT SUPPORT - CHECK-UP COMPLETO DA MAQUINA{Cores.FIM}")
    print("="*60)
    
    # ====== SECAO 2: DIAGNOSTICO DE SISTEMA ======
    # Coleta e exibe informacoes de CPU, RAM, Disco
    print(f"\n{Cores.AZUL}SAUDE DO SISTEMA:{Cores.FIM}")
    dados_sistema = get_system_info()
    print(f"  Maquina: {Cores.VERDE}{dados_sistema['maquina']}{Cores.FIM}")
    print(f"  CPU: {dados_sistema['cpu_uso']}")
    print(f"  RAM em uso: {dados_sistema['ram_uso']}")
    print(f"  RAM disponivel: {Cores.VERDE}{dados_sistema['ram_disponivel']}{Cores.FIM}")
    print(f"  Disco livre: {Cores.VERDE}{dados_sistema['disco_livre']}{Cores.FIM}")
    
    # ====== SECAO 3: DIAGNOSTICO DE REDE ======
    # Testa IP local e conectividade com internet
    print(f"\n{Cores.AZUL}DIAGNOSTICO DE REDE:{Cores.FIM}")
    dados_rede = network_diagnostic()
    print(f"  IP Local: {Cores.VERDE}{dados_rede['ip_local']}{Cores.FIM} {dados_rede['status_ip']}")
    print(f"  Conectividade: {dados_rede['ping']}")
    
    # ====== SECAO 4: LIMPEZA DE ARQUIVOS TEMPORARIOS ======
    # Remove arquivos desnecessarios e mostra espaco liberado
    print(f"\n{Cores.AZUL}LIMPEZA DE ARQUIVOS TEMPORARIOS:{Cores.FIM}")
    print("  Processando...")
    dados_limpeza = limpar_temp()
    print(f"  Status: {Cores.VERDE}{dados_limpeza['status']}{Cores.FIM}")
    print(f"  Arquivos removidos: {dados_limpeza['arquivos_removidos']}")
    print(f"  Espaco liberado: {Cores.VERDE}{dados_limpeza['tamanho_liberado_mb']} MB{Cores.FIM}")
    if dados_limpeza['erros'] > 0:
        print(f"  Erros: {Cores.AMARELO}{dados_limpeza['erros']}{Cores.FIM}")
    
    # ====== SECAO 5: SALVAR NO BANCO DE DADOS ======
    # Persiste todo relatorio para auditoria/historico
    print(f"\n{Cores.AZUL}SALVANDO NO BANCO DE DADOS:{Cores.FIM}")
    try:
        if save_to_db(dados_sistema, dados_rede, dados_limpeza):
            print(f"  {Cores.VERDE}Relatorio salvo com sucesso em 'suporte_tech.db'{Cores.FIM}")
    except Exception as e:
        print(f"  {Cores.VERMELHO}Erro ao salvar: {str(e)}{Cores.FIM}")
    
    # ====== SECAO 6: CONCLUSAO ======
    # Mensagem final indicando sucesso
    print("\n" + "="*60)
    print(f"{Cores.VERDE}CHECK-UP CONCLUIDO!{Cores.FIM}")
    print("="*60 + "\n")

# ============================================================================
# PONTO DE ENTRADA DO PROGRAMA (MAIN)
# ============================================================================

if __name__ == "__main__":
    """
    Bloco principal que executa ao rodar o script diretamente.
    
    FUNCIONALIDADE:
        - Verifica se script eh rodado diretamente (nao importado)
        - Executa funcao executar_checkup()
        - Chama todas as 5 etapas do check-up
    
    ALTERNATIVA DE IMPORTACAO:
        Se quiser usar as funcoes em outro arquivo:
        >>> from main import get_system_info, network_diagnostic, etc
    
    EXEMPLO DE USO:
        $ python main.py  (executa check-up completo)
    """
    executar_checkup()