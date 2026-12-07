import os
from bloom_filter import bloom_filter_add, calculate_hash_and_array_size, bloom_filter_check
from db_query import add_many_to_db, check_record_in_db
import bitarray
import sqlite3
import time


#SISTEMA DEVERA PERMITIR A DEFINICAO DA QUANTIDADE ESPERADA DE REGISTROS E DE UMA TAXA MAXIMA DESEJADA DE ALARMES FALSOS
db_size = int(input("Digite a quantidade esperada de registros: "))
desired_false_alarms = float(input("Digite a taxa máxima desejada de alarmes falsos (ex: 0.01 = 1%): "))
configuration = str(input(f"Nome da configuração escolhida: "))

#Calcular tamanho do array de bits e numero de funcoes hash
hash_size, bit_array_size = calculate_hash_and_array_size(db_size, desired_false_alarms)

print(f"Tamanho do array de bits: {bit_array_size}")
print(f"Número de funções hash: {hash_size}")

bit_array = bitarray.bitarray(bit_array_size)
bit_array.setall(0)

memo_bytes = bit_array.buffer_info()[1] / 1024 / 1024

print(f"Memória utilizada pelo array de bits: {memo_bytes:.2f} MB")

#------------------------------------------------------------------------
# APAGA O BANCO ANTIGO 

DB = "sentinela.db"
TABELA = "sentinela_table"

caminho = os.path.abspath(DB)

if not os.path.exists(DB):
    print(f"Nada a apagar: {caminho} não existe. Continuando...")
else:
    # 1) Tenta apagar a tabela primeiro 
    try:
        con = sqlite3.connect(DB)
        con.execute(f"DROP TABLE IF EXISTS {TABELA}")
        con.commit()
        con.execute("VACUUM")
        con.close()
        print(f"Tabela '{TABELA}' apagada.")
    except sqlite3.Error as e:
        print(f"Não deu pra apagar a tabela: {e}")

    # 2) Apaga o arquivo .db 
    for sufixo in ("", "-journal", "-wal", "-shm"):
        arquivo = DB + sufixo
        if os.path.exists(arquivo):
            try:
                os.remove(arquivo)
                print(f"Apagado: {arquivo}")
            except PermissionError:
                print(f"Não consegui apagar {arquivo}. Feche o que estiver usando o banco e tente de novo.")
                raise SystemExit

#---------------------------------------------------------------------------------

print("Iniciando a inserção de registros no Bloom Filter e no banco de dados...")
time_start = time.perf_counter()

batch = []
batch_size = db_size * 0.01

connection = sqlite3.connect('sentinela.db')

with open('historico.txt', 'r') as file:
    for line in file:
        line = line.strip()
        bloom_filter_add(line, bit_array, hash_size, bit_array_size)
        
        batch.append(line)
        
        if len(batch) >= batch_size:
            add_many_to_db(connection,batch)
            batch.clear()
        
if batch:
    add_many_to_db(connection, batch)
    batch.clear()

connection.close()

historic_execution_time = time.perf_counter() - time_start

#---------------------------------------------------------------------------------------------------------------------------------

print("Iniciando a verificação de registros no Bloom Filter e no banco de dados...")
time_start = time.perf_counter()

connection = sqlite3.connect('sentinela.db')

#Checando registros de consulta
definitive_queries = 0
excluded_queries = 0
false_alarms = 0

folder = f'results/{configuration}'
os.makedirs(folder, exist_ok=True)

with open('consultas.txt', 'r') as file, \
    open(f'results/{configuration}/possivelmente_conhecido.txt', 'w') as unknown_records_file, \
    open(f'results/{configuration}/definitivamente_desconhecido.txt', 'w') as known_records_file:

    for line in file:
        line = line.strip()
        bloom_filter_check_result = bloom_filter_check(line, bit_array, hash_size, bit_array_size)
        match (bloom_filter_check_result):
            case "POSSIVELMENTE_CONHECIDO":
                definitive_queries += 1
                check_record_result = check_record_in_db(connection, line)
                known_records_file.write(f"{line} \n Classificacao: {check_record_result} \n Verificacao definitiva: {check_record_result} \n")
                if check_record_result == "NAO_ENCONTRADO":
                    false_alarms += 1
            
            case "DEFINITIVAMENTE_DESCONHECIDO":
                unknown_records_file.write(f"{line} \n Classificacao: {bloom_filter_check_result} \n Verificacao definitiva: DISPENSADA \n")
                excluded_queries += 1

connection.close()

consults_execution_time = time.perf_counter() - time_start

if excluded_queries < 1:
    false_alarm_rate = "Nenhuma taxa de alarmes falsos calculada, pois não houve consultas dispensadas."
else:
    false_alarm_rate = f"Taxa de alarmes falsos: {false_alarms / excluded_queries * 100:.2f}%"

print("Criando resumo da execução...")

summary = f'Quantidade de registros inseridos: {db_size}\n'
summary += f'Taxa maxima desejada de alarmes falsos: {desired_false_alarms}\n'
summary += f'Tamanho do array de bits: {bit_array_size}\n'
summary += f"Numero de funcoes hash: {hash_size}\n"
summary += f'Memoria utilizada pelo array de bits: {memo_bytes:.2f} MB\n'
summary += f"Tempo de execucao da insercao de registros: {historic_execution_time:.2f} segundos\n"
summary += f"Tempo de execucao das consultas: {consults_execution_time:.2f} segundos\n"
summary += f"Quantidade de consultas dispensadas: {excluded_queries}\n"
summary += f"Quantidade de consultas definitivas realizadas: {definitive_queries}\n"
summary += f"Quantidade de alarmes falsos: {false_alarms}\n"
summary += f"Taxa de alarmes falsos: {false_alarm_rate}\n"

with open(f'results/{configuration}/summary.txt', 'w') as summary_file:
    summary_file.write(summary)

