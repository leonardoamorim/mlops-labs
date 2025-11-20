import pandas as pd
import os
import yaml

# Carrega os parâmetros
params = yaml.safe_load(open("params.yaml"))['process']

# Diretórios de entrada e saída
raw_data_path = os.path.join('data', 'sample_data.csv')
processed_data_dir = 'data_processed'
os.makedirs(processed_data_dir, exist_ok=True)
output_path = os.path.join(processed_data_dir, 'processed_data.csv')

# Lê os dados brutos
df = pd.read_csv(raw_data_path)

# Processamento simples: remover linhas com idade abaixo do limite
age_threshold = params['age_threshold']
df_processed = df[df['Age'] >= age_threshold].copy()
df_processed['processed'] = True

# Salva os dados processados
df_processed.to_csv(output_path, index=False)

print(f"Dados processados e salvos em {output_path}")
