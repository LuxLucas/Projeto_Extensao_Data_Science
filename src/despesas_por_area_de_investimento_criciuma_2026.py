import pandas as pd
import numpy as np
import multiprocessing as mp
import collections
from decimal import Decimal
import matplotlib.pyplot as plt

# Leitura do dataset
dataset = pd.read_csv('./sample_data/despesas_orcadas.csv')

# Primeiras linhas do dataset
dataset.head()

# Relação de linhas e colunas
dataset.shape

# Descrição sobre as colunas
dataset.info()

# Descrição estatística
dataset.describe()

# Filtrar colunas usadas na análise
filtred_columns = dataset[['descricaoFuncao', 'valorPago']]
filtred_columns.head()

# Verifica quantos núcleos estão disponíveis
cores = mp.cpu_count()
print(f"Núcleos disponíveis: {cores}")

# Trata os valores recebidos
def mapper(item:tuple) -> tuple:
  name, paid = item
  return (name.strip().upper(), Decimal(str(paid)))

# Soma os valores da área recebida
def reducer(item:tuple) -> tuple:
  name, paids = item
  return (name, sum(paids))

# Função para processamento paralelo
def multiprocessing_reduce(data:pd.DataFrame) -> dict:

  # Transforma as linhas da tabela em tuplas
  data_tuples = list(data.itertuples(index=False, name=None))

  with mp.Pool(processes=mp.cpu_count()) as pool:

    # Lista com tuplas tratadas
    map_results = pool.map(mapper, data_tuples)

    # Agrupa gastos da mesma área
    shuffle_data = collections.defaultdict(list)
    for name, value in map_results:
      shuffle_data[name].append(value)

    # Soma os gastos da mesma área
    results = pool.map(reducer, shuffle_data.items())

    return results

# Gastos totais por área de investimento
reduced_filtred_columns = multiprocessing_reduce(filtred_columns)
expenses = pd.DataFrame(data=reduced_filtred_columns, columns=['Área', 'Valor Pago'])

# Ordenar por 'Valor Pago' de forma crescente
expenses_sorted_by_paid = expenses.sort_values(by='Valor Pago')
expenses_sorted_by_paid

# Formatar valor numérico para duas casas decimais
expenses_sorted_by_paid['Valor Pago'] = pd.to_numeric(expenses_sorted_by_paid['Valor Pago'], errors='coerce')
pd.options.display.float_format = '{:.2f}'.format
expenses_sorted_by_paid.describe()

# Criar gráfico com o resultado
plt.figure(figsize=(14, 7))

plt.barh(expenses_sorted_by_paid['Área'], expenses_sorted_by_paid['Valor Pago'], color='green')

plt.xlabel('Investimento (R$)')
plt.ylabel('Categoria')
plt.title('Comparação de Despesas por Área de Investimento - Criciúma 2026')

plt.tight_layout()

plt.show()
