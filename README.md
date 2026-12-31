# Predictive Maintenance Platform

[![CI/CD](https://github.com/yutasatoru1-eng/predictive-maintenance/actions/workflows/ci.yml/badge.svg)](https://github.com/yutasatoru1-eng/predictive-maintenance/actions/workflows/ci.yml)

Machines usually show signs before they break. This project streams sensor readings,
predicts whether a machine is about to fail, and shows an alert before it does.

The sensor data is simulated. The goal is to practise the whole path of a machine
learning system: streaming, model, API, automated delivery and monitoring.

![Web page showing three machines, one about to fail, with its charts and the alert history](docs/web.png)

## How it works

```mermaid
flowchart LR
    simulator[Simulator] --> kafka[Kafka]
    kafka --> consumer[Consumer]
    consumer --> db[(PostgreSQL)]
    consumer <-->|prediction| api
    db --> dashboard[Streamlit dashboard]
    dashboard <-->|prediction| api[FastAPI + CatBoost]
    db --> api
    api <--> web[React web page]
    api --> prometheus[Prometheus]
    prometheus --> grafana[Grafana]
    db --> drift[Drift check]
```

| Part | Role |
|---|---|
| `simulator.py` | Three machines send temperature, vibration and pressure every second until they fail |
| Kafka | Carries the readings and keeps them if a reader stops |
| `consumer.py` | Saves the readings in PostgreSQL, asks the API about each one and records alerts |
| `api.py` | Serves the model, the latest readings and the alert history |
| `frontend/` | React web page: status of each machine, live charts and alert history |
| `dashboard.py` | Shows the machine's status live |
| `drift.py` | Checks that recent readings still look like the training data |
| `retrain.py` | Trains a new model and keeps it only if it is clearly better |
| Prometheus and Grafana | Watch the API: status, predictions and alerts |

## Results

The model predicts whether a machine has 10 readings or fewer left. Of 500
simulated machine lives, 400 train it and the other 100 test it.

| Method | Precision | Recall |
|---|---|---|
| Simple rule: temperature above 80 | 0.36 | 1.00 |
| CatBoost model | 0.80 | 0.74 |

The rule catches every dangerous reading but is wrong about two times out of three. The model's
alerts are far more reliable, but it misses about one dangerous reading in four. These
numbers come from one run and change a little each time, because the data is random.

### Test on NASA engine data

I also tested the approach on [NASA's turbofan engine data](https://data.nasa.gov/docs/legacy/CMAPSSData.zip)
(C-MAPSS, FD001), a public benchmark. These engines have 21 sensors, so a new model is trained
the same way: 100 engines train it and 100 others test it. The question is
whether an engine has 30 flights or fewer left. Results on the last known flight of each
test engine, where 25 of 100 were in danger:

| Method | Precision | Recall |
|---|---|---|
| Best rule on one sensor | 0.69 | 0.80 |
| CatBoost, one flight at a time | 0.89 | 0.64 |
| CatBoost, with the trend of the last flights | 0.91 | 0.84 |

A model that sees one flight at a time misses 9 of the 25 engines in danger. Giving it each
sensor's average over 20 flights, and how much that average changed, brings this down to 4,
with only 2 false alarms (the simple rule gives 9). The 4 missed engines still had 18 to 29
flights left.

I chose the trend and the alert limit using only the training engines, aiming to catch 90% of
dangerous flights. The test engines gave less: 84% on their last flight, 75% over all flights.

    python nasa_engines.py

## Run it

You need Docker and Python 3.12. Create a `.env` file containing
`POSTGRES_PASSWORD=your-password`, then:

    pip install -r requirements.txt
    python generate_data.py
    python train_model.py
    docker compose up -d --build

Then start the three machines:

    python simulator.py

The Streamlit dashboard is optional: `streamlit run dashboard.py`.

| Page | Address |
|---|---|
| React web page | http://localhost:8080 |
| Streamlit dashboard | http://localhost:8501 |
| API | http://localhost:8000/docs |
| Grafana (first login: admin / admin) | http://localhost:3000 |

To change the web page and see the result live, you need Node.js 22.12 or newer:

    cd frontend
    npm install
    npm run dev

Then open http://localhost:5173.

To try only the API, use the published image:

    docker run --rm -p 8000:8000 ghcr.io/yutasatoru1-eng/predictive-maintenance-api:latest

## CI/CD

On each push to `main`, GitHub Actions generates the data, trains the model, runs the
tests, builds the Docker images, and checks that the API and web page answer together.
Only then does it publish those two images to GitHub Container Registry.

## Monitoring

![Grafana dashboard of the API](docs/grafana.png)

## Drift and retraining

Drift means the live data no longer looks like the training data. `drift.py` compares
readings at the same pressure, because 80 degrees is normal on a worn machine but
strange on a new one.

    python simulator.py --drift         # the sensor of M1 reads 5 degrees too high
    python simulator.py --heavy-load    # all machines really work harder
    python drift.py                     # checks the last 50 readings of each machine

| Situation | Temperature | Vibration | What to do |
|---|---|---|---|
| Normal | ok | ok | Nothing |
| Broken temperature sensor | DRIFT | ok | Repair the sensor |
| Heavier load | DRIFT | DRIFT | Retrain the model |

A person decides, because retraining on a broken sensor would teach the model wrong
numbers. To retrain for the heavier load:

    python generate_data.py --heavy-load
    python retrain.py
    docker compose up -d --build api

To go back, run `generate_data.py` and `train_model.py`, then rebuild the API again.

## Kubernetes and Terraform

Both run the API on a local cluster, such as the one in Docker Desktop. Kubernetes
keeps two copies running and replaces any that stops.

With kubectl:

    kubectl apply -f k8s/
    kubectl port-forward service/api 8001:8000
    kubectl delete -f k8s/

Or with Terraform, in a separate namespace:

    cd terraform
    terraform init
    terraform plan
    terraform apply
    terraform destroy

## Limits

- The live system uses simulated machines. NASA's engine data is also produced by a
  simulator, though a much more detailed one, so nothing was tested on a real machine.
- Only three machines are simulated live.
- The drift check uses pressure as its reference, so a broken pressure sensor would
  make the other two look wrong.
- A retrained model runs locally only. The pipeline always trains on the normal data.
- Only the API runs on Kubernetes, on a single computer.

## Next steps

- Give the live model the trend of the last readings too, as in the NASA test
- Add a login and host the page online
