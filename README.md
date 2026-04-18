# Orate Feast Feature Store

Production-ready [Feast](https://docs.feast.dev/) feature repository for the Orate ML platform. Manages user, merchant, and transaction features for fraud detection, recommendations, and personalization.

## Architecture

```mermaid
flowchart LR
    subgraph sources [Data Sources]
        BQ[BigQuery / Parquet]
        Stream[Streaming Push API]
    end

    subgraph feast [Feast]
        Registry[(SQL Registry)]
        Offline[Offline Store]
        Online[Redis Online Store]
        FV[Feature Views]
        FS[Feature Services]
    end

    subgraph consumers [Consumers]
        Train[Training Pipelines]
        Infer[Real-time Inference]
    end

    BQ --> Offline
    Stream --> Online
    FV --> Registry
    Offline -->|materialize| Online
    FS --> Train
    FS --> Infer
    Train --> Offline
    Infer --> Online
```

## Repository layout

```
Orate_fs/feature_repo/
├── feature_store.yaml          # Local dev config (SQLite online store)
├── configs/
│   ├── staging/                # Redis + SQL registry
│   └── production/             # Redis + BigQuery + SQL registry
├── definitions/
│   ├── entities.py             # user, merchant, transaction
│   ├── sources.py              # Parquet / DWH sources
│   ├── feature_views.py        # Batch, push, and on-demand views
│   └── feature_services.py     # Versioned feature bundles
├── scripts/                    # Operational scripts (feastignored)
└── data/                       # Local parquet + registry artifacts
```

## Quick start

```bash
# 1. Install
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# 2. Generate sample data and register definitions
make data apply

# 3. Materialize features to online store
make materialize

# 4. Build training dataset (point-in-time correct)
make train

# 5. Fetch online features for inference
make online
```

## Feature catalog

| Feature Service | Use Case | Key Features |
|---|---|---|
| `fraud_detection_training_v1` | Fraud model training | Batch features only (point-in-time correct) |
| `fraud_detection_serving_v1` | Real-time fraud scoring | Batch + push velocity + on-demand derived signals |
| `recommendation_v1` | Merchant recommendations | User profile, activity, merchant stats |
| `user_profile_serving_v1` | Personalization APIs | Lightweight user features |

## Environments

| Environment | Config | Online Store | Offline Store | Registry |
|---|---|---|---|---|
| **Dev** | `feature_store.yaml` | SQLite | Local Parquet | File |
| **Staging** | `configs/staging/` | Redis | File | PostgreSQL |
| **Production** | `configs/production/` | Redis | BigQuery | PostgreSQL |

Copy `.env.example` to `.env` and set credentials for staging/production:

```bash
cp .env.example .env
make infra-up   # starts Postgres + Redis locally
make apply-staging
```

Apply to production (typically via CI/CD):

```bash
FEAST_FS_YAML_FILE_PATH=configs/production/feature_store.yaml feast apply
```

## Operational scripts

| Script | Purpose |
|---|---|
| `scripts/generate_sample_data.py` | Create synthetic parquet datasets |
| `scripts/materialize.py` | Batch materialize offline → online |
| `scripts/historical_retrieval.py` | Build training datasets |
| `scripts/online_inference.py` | Real-time feature lookup |
| `scripts/push_streaming_features.py` | Push velocity features via Push API |

## Production checklist

- [ ] Replace Parquet `FileSource` paths with BigQuery/Snowflake/Redshift sources
- [ ] Configure SQL registry (PostgreSQL) — never use file registry in prod
- [ ] Set `REDIS_CONNECTION_STRING` and enable Redis persistence/replication
- [ ] Wire materialization into Airflow/Dagster with incremental schedules
- [ ] Add data quality checks before materialization
- [ ] Monitor online store latency and materialization freshness
- [ ] Version feature services when changing schemas (`_v2`, etc.)

## Testing

```bash
make test
```

## References

- [Feast documentation](https://docs.feast.dev/)
- [Running Feast in production](https://docs.feast.dev/how-to-guides/running-feast-in-production)
- [Structuring feature repos](https://docs.feast.dev/how-to-guides/feast-snowflake-gcp-aws/structuring-repos)
