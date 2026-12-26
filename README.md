# Predictive Maintenance Platform

Real-time failure prediction on simulated machine sensors (work in progress).

## Run

    Create a `.env` file containing `POSTGRES_PASSWORD=your-password`, then:

    docker compose up -d
    pip install -r requirements.txt
    python consumer.py    # terminal 1
    python simulator.py   # terminal 2

## Roadmap

- [x] Sensor simulator
- [ ] Kafka and database
- [ ] Failure model and API
- [ ] Dashboard, Docker Compose, CI/CD
- [ ] Drift detection and retraining
- [ ] Kubernetes, Terraform, monitoring