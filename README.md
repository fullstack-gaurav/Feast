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

