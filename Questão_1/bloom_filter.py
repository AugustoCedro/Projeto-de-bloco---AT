import math
import mmh3

def calculate_hash_and_array_size(record_size, false_alarm):
    #Definir tamanho do array de bits
    array_size = math.ceil(-record_size * (math.log(false_alarm)) / (math.log(2) ** 2))

    #Definir numero de funções hash
    hash_size = round((array_size / record_size) * math.log(2))

    return hash_size, array_size


def get_hash_index(record, hash_size, array_size):

    #Aplicando Double Hashing para gerar indices de hash
    #Primeiro hash
    hash1 = mmh3.hash(record, 42)  

    #Segundo hash
    hash2 = mmh3.hash(record, 128)

    index_list = []
    for i in range(hash_size):
        index = (hash1 + i * hash2) % array_size
        index_list.append(index)
        
    return index_list


def bloom_filter_add(record, bit_array, hash_size, array_size):
    for index in get_hash_index(record, hash_size, array_size):
        bit_array[index] = 1


def bloom_filter_check( record, bit_array, hash_size, array_size):
    for index in get_hash_index(record, hash_size, array_size):
        if not bit_array[index]:
            return "DEFINITIVAMENTE_DESCONHECIDO"
    
    return "POSSIVELMENTE_CONHECIDO"