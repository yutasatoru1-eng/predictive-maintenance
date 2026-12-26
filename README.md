# Predictive Maintenance Platform

Real-time failure prediction on simulated machine sensors (work in progress).

## Run

    docker run -d --name kafka -p 9092:9092 apache/kafka:latest
    pip install -r requirements.txt
    python simulator.py

## Roadmap

- [x] Sensor simulator
- [ ] Kafka and database
- [ ] Failure model and API
- [ ] Dashboard, Docker Compose, CI/CD
- [ ] Drift detection and retraining
- [ ] Kubernetes, Terraform, monitoring