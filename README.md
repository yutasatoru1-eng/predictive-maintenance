# Predictive Maintenance Platform

Real-time failure prediction on simulated machine sensors (work in progress).

## Run

    Create a `.env` file containing `POSTGRES_PASSWORD=your-password`, then:

    docker compose up -d
    pip install -r requirements.txt
    python consumer.py    # terminal 1
    python simulator.py   # terminal 2

### Check for drift

    python generate_data.py          # creates training_data.csv, needed once
    python drift.py                  # after a normal run: ok
    python simulator.py --drift      # imitates a sensor that reads 5 degrees too high
    python drift.py                  # temperature: DRIFT

### Retrain after a real change

Drift has two causes: a broken sensor (repair it) or machines that really changed
(retrain). A person decides, then `retrain.py` keeps the new model only if it is
clearly better on machines it never saw.

    python generate_data.py --heavy-load    # new data: machines now work harder
    python retrain.py                       # compares the old and new models
    docker compose up -d --build api        # serves the new model locally

To go back to the original model:

    python generate_data.py
    python train_model.py
    docker compose up -d --build api

### Monitoring

`docker compose up -d` also starts Prometheus and Grafana. Open http://localhost:3000
(first login: admin / admin) and choose the "Predictive Maintenance API" dashboard.

### Run the API on Kubernetes

    kubectl apply -f k8s/
    kubectl get pods
    kubectl port-forward service/api 8001:8000

Then open http://localhost:8001/docs. Kubernetes keeps 2 copies running and replaces
any that stops. `kubectl delete -f k8s/` removes everything.

### Or create it with Terraform

    cd terraform
    terraform init
    terraform plan      # shows what will change
    terraform apply     # does it
    terraform destroy   # removes it

This runs on the local Docker Desktop cluster, in its own namespace.

### Run only the API, from the published image

    docker run --rm -p 8000:8000 ghcr.io/yutasatoru1-eng/predictive-maintenance-api:latest

Then open http://localhost:8000/docs.

## Roadmap

- [x] Sensor simulator
- [x] Kafka and database
- [x] Failure model and API
- [x] Dashboard, Docker Compose, CI
- [x] CD: publish the API image
- [x] Drift detection
- [x] Retraining, approved by a person
- [x] Monitoring with Prometheus and Grafana
- [x] Kubernetes
- [x] Terraform


