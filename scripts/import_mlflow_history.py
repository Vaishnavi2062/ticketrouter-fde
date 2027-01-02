import json
import os
import mlflow
from mlflow.tracking import MlflowClient

HISTORY_FILE = "mlflow_history.json"

if not os.path.exists(HISTORY_FILE):
    raise FileNotFoundError(HISTORY_FILE)

client = MlflowClient()

with open(HISTORY_FILE, "r") as f:
    history = json.load(f)

for experiment_data in history:
    name = experiment_data["experiment_name"]

    experiment = client.get_experiment_by_name(name)

    if experiment is None:
        experiment_id = client.create_experiment(name)
    else:
        experiment_id = experiment.experiment_id

    existing_runs = client.search_runs(
        experiment_ids=[experiment_id],
        max_results=1000
    )

    imported_ids = {
        run.data.tags.get("source_original_run_id")
        for run in existing_runs
    }

    for original in experiment_data["runs"]:
        original_id = original["run_id"]

        if original_id in imported_ids:
            print("Already imported:", original_id)
            continue

        run = client.create_run(
            experiment_id=experiment_id,
            start_time=original.get("start_time")
        )

        new_id = run.info.run_id

        for key, value in original.get("params", {}).items():
            client.log_param(new_id, key, value)

        for key, value in original.get("metrics", {}).items():
            client.log_metric(new_id, key, value)

        for key, value in original.get("tags", {}).items():
            client.set_tag(new_id, key, str(value))

        client.set_tag(new_id, "source_original_run_id", original_id)

        client.set_terminated(
            new_id,
            status=original.get("status", "FINISHED"),
            end_time=original.get("end_time")
        )

        print("Imported:", name, original_id, "->", new_id)

print("MLflow history import completed.")
