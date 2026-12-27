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
- [x] Kafka and database
- [x] Failure model and API
- [x] Dashboard, Docker Compose, CI/CD
- [ ] Drift detection and retraining
- [ ] Kubernetes, Terraform, monitoring

![alt text](image-2.png)
