# ML Results - Fraud Detection

- Model name: fraud_detection
- Version: 1.0.0-20261202221039
- Dataset size: 500
- Best model: gradient_boosting
- Best F1: 0.6667

## Model comparison (holdout)

| Model | Precision | Recall | Accuracy | F1 | FPR |
|---|---|---|---|---|---|
| random_forest | 0.6000 | 0.6000 | 0.9600 | 0.6000 | 0.0211 |
| isolation_forest | 0.1250 | 0.2000 | 0.8900 | 0.1538 | 0.0737 |
| logistic_regression | 0.3571 | 1.0000 | 0.9100 | 0.5263 | 0.0947 |
| gradient_boosting **(best)** | 0.5714 | 0.8000 | 0.9600 | 0.6667 | 0.0316 |

## Best model confusion matrix

```
[[92, 3], [1, 4]]
```

## Best model metrics

- precision: 0.5714
- recall: 0.8000
- accuracy: 0.9600
- f1_score: 0.6667
- false_positive_rate: 0.0316

## Features

- amount
- hour
- dayofweek
- country_risk
- device_novelty
- frequency_count
- avg_amount
- time_since_last_tx
- deviation_from_avg
- transaction_type_encoded
