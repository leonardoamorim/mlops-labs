import mlflow
import pandas as pd

def predict_from_registry(model_name, stage="Production"):
    """
    Load a model from the MLflow Model Registry and make a prediction.
    """
    try:
        # Set the tracking URI to connect to the MLflow server container
        mlflow.set_tracking_uri("http://mlflow:5000")
        
        # Load the model from the registry
        model_uri = f"models:/{model_name}/{stage}"
        print(f"Loading model from: {model_uri}")
        loaded_model = mlflow.pyfunc.load_model(model_uri)
        
        # Prepare sample data for prediction
        data = ["I loved this movie, it was fantastic!", 
                "The plot was predictable and the acting was mediocre."]
        
        # Make predictions
        predictions = loaded_model.predict(data)
        
        # The output from a transformers pipeline is a list of dicts
        # Let's format it nicely.
        for text, result in zip(data, predictions):
            label = result['label']
            score = result['score']
            print(f"Text: '{text}'\n  -> Prediction: {label} (Score: {score:.4f})\n")

    except mlflow.exceptions.MlflowException as e:
        print(f"Error loading model: {e}")
        print(f"Have you promoted a version of model '{model_name}' to the '{stage}' stage?")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    MODEL_NAME = "bert-sentiment-analysis"
    predict_from_registry(MODEL_NAME, stage="Production")
