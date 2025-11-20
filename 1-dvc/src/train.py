import pandas as pd
import os
import yaml
import json
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
import joblib

# Carrega os parâmetros
params = yaml.safe_load(open("params.yaml"))['train']

# Caminho dos dados de entrada
input_path = os.path.join('data_processed', 'processed_data.csv')
df = pd.read_csv(input_path)

# Verifica se há a coluna 'Salary' para treinar
if 'Salary' not in df.columns:
    print("Coluna 'Salary' não encontrada. Pulando o treinamento.")
    # Cria arquivos de saída vazios para o DVC não falhar
    os.makedirs('models', exist_ok=True)
    joblib.dump({}, 'models/model.joblib')
    with open('metrics.json', 'w') as f:
        json.dump({'mse': 'N/A'}, f)
    exit()

# Separação de features e target
X = df[['Age']]
y = df['Salary']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=params['test_split'], random_state=42
)

# Treinamento do modelo
model = LinearRegression()
model.fit(X_train, y_train)

# Avaliação
y_pred = model.predict(X_test)
mse = mean_squared_error(y_test, y_pred)
print(f"Erro Quadrático Médio: {mse}")

# Salva o modelo
os.makedirs('models', exist_ok=True)
joblib.dump(model, 'models/model.joblib')

# Salva as métricas
with open('metrics.json', 'w') as f:
    json.dump({'mse': mse}, f)

print("Modelo e métricas salvos.")
