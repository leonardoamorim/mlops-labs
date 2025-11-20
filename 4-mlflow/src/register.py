import mlflow
import argparse

# Set MLflow tracking URI
mlflow.set_tracking_uri("http://mlflow:5000")

def register_model(run_id, model_name):
    """
    Register a model from a given run ID to the MLflow Model Registry.
    """
    try:
        model_uri = f"runs:/{run_id}/sentiment-model"
        print(f"Registering model from URI: {model_uri}")
        
        # Register the model
        model_version = mlflow.register_model(
            model_uri=model_uri,
            name=model_name
        )
        
        print(f"Model '{model_name}' registered successfully.")
        print(f"Version: {model_version.version}")
        print(f"Stage: {model_version.current_stage}")

        # You can also transition the model to a specific stage here
        client = mlflow.tracking.MlflowClient()
        client.transition_model_version_stage(
            name=model_name,
            version=model_version.version,
            stage="Staging",
            archive_existing_versions=True
        )
        print(f"Model version {model_version.version} transitioned to 'Staging'.")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Register a model in MLflow Model Registry.")
    parser.add_argument(
        "--run_id", 
        type=str, 
        required=True, 
        help="The run ID from which to register the model."
    )
    parser.add_argument(
        "--model_name", 
        type=str, 
        default="bert-sentiment-analysis", 
        help="The name to register the model under."
    )
    
    args = parser.parse_args()
    register_model(args.run_id, args.model_name)
