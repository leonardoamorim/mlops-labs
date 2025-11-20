import pandas as pd
import os

# Versão 1: Dados iniciais
data_v1 = {
    'Name': ['Alice', 'Bob', 'Charlie'],
    'Age': [25, 30, 35],
    'City': ['New York', 'Los Angeles', 'Chicago']
}
df = pd.DataFrame(data_v1)

# # Versão 2: Adicionar uma nova linha
# new_row_v2 = {'Name': 'David', 'Age': 40, 'City': 'Houston'}
# df.loc[len(df.index)] = new_row_v2

# # Versão 3: Adicionar mais uma linha e uma coluna
# new_row_v3 = {'Name': 'Eve', 'Age': 28, 'City': 'Phoenix'}
# df.loc[len(df.index)] = new_row_v3
# df['Salary'] = [55000, 60000, 65000, 70000, 58000]

# Cria o diretório se não existir
data_dir = 'data'
os.makedirs(data_dir, exist_ok=True)
file_path = os.path.join(data_dir, 'sample_data.csv')

# Salva o DataFrame em um arquivo CSV
df.to_csv(file_path, index=False)

print(f"Arquivo CSV salvo em {file_path}")
