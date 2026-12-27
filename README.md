# Predictive Maintenance Platform

Real-time failure prediction on simulated machine sensors (work in progress).

## Run

    Create a `.env` file containing `POSTGRES_PASSWORD=your-password`, then:

    docker compose up -d
    pip install -r requirements.txt
    python consumer.py    # terminal 1
    python simulator.py   # terminal 2

### Run only the API, from the published image

    docker run --rm -p 8000:8000 ghcr.io/yutasatoru1-eng/predictive-maintenance-api:latest

Then open http://localhost:8000/docs.

## Roadmap

- [x] Sensor simulator
- [x] Kafka and database
- [x] Failure model and API
- [x] Dashboard, Docker Compose, CI
- [x] CD: publish the API image
- [ ] Drift detection and retraining
- [ ] Kubernetes, Terraform, monitoring

![alt text](image-2.png)
