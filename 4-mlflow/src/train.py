import mlflow
import os
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)
from datasets import load_dataset
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import numpy as np

# Set MLflow tracking URI to connect to the MLflow server container
mlflow.set_tracking_uri("http://mlflow:5000")
# Set experiment. If it does not exist, it will be created.
try:
    mlflow.create_experiment("Sentiment Analysis")
except mlflow.exceptions.MlflowException:
    print("Experiment 'Sentiment Analysis' already exists.")
mlflow.set_experiment("Sentiment Analysis")

# --- 1. Load and prepare dataset ---
# Using a smaller subset for quick training/testing
dataset = load_dataset("imdb", split="test").shuffle(seed=42).select(range(1000))
train_test_split = dataset.train_test_split(test_size=0.2)
train_dataset = train_test_split['train']
test_dataset = train_test_split['test']

tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")

def tokenize_function(examples):
    return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=512)

train_dataset = train_dataset.map(tokenize_function, batched=True)
test_dataset = test_dataset.map(tokenize_function, batched=True)
train_dataset.set_format("torch", columns=["input_ids", "attention_mask", "label"])
test_dataset.set_format("torch", columns=["input_ids", "attention_mask", "label"])

# --- 2. Define Model and Metrics ---
model = AutoModelForSequenceClassification.from_pretrained("distilbert-base-uncased", num_labels=2)

def compute_metrics(pred):
    labels = pred.label_ids
    preds = np.argmax(pred.predictions, axis=1)
    precision, recall, f1, _ = precision_recall_fscore_support(labels, preds, average='binary')
    acc = accuracy_score(labels, preds)
    return {
        'accuracy': acc,
        'f1': f1,
        'precision': precision,
        'recall': recall
    }

# --- 3. Training ---
with mlflow.start_run() as run:
    run_id = run.info.run_id
    print(f"Starting run with ID: {run_id}")

    # Log parameters
    learning_rate = 2e-5
    epochs = 1
    model_name = "distilbert-base-uncased"
    mlflow.log_param("learning_rate", learning_rate)
    mlflow.log_param("epochs", epochs)
    mlflow.log_param("model_name", model_name)

    training_args = TrainingArguments(
        output_dir="./results",
        num_train_epochs=epochs,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        learning_rate=learning_rate,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        logging_dir='./logs',
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
        compute_metrics=compute_metrics,
    )

    trainer.train()

    # --- 4. Evaluation and Logging Metrics ---
    eval_results = trainer.evaluate()
    print(f"Evaluation results: {eval_results}")
    
    # MLflow can automatically log metrics from the trainer
    # but we do it manually for clarity
    mlflow.log_metrics({
        "eval_loss": eval_results["eval_loss"],
        "eval_accuracy": eval_results["eval_accuracy"],
    })


    # --- 5. Logging model to MLflow as an artifact ---
    print("Logging model artifact to MLflow...")
    mlflow.transformers.log_model(
        transformers_model={"model": trainer.model, "tokenizer": tokenizer},
        artifact_path="sentiment-model", # This is a directory name within the run's artifacts
        input_example=["MLflow is a great tool for MLOps."],
    )
    
    print(f"Model saved as an artifact in run ID: {run_id}")
    print("Next, run register.py with this run ID to register the model.")
