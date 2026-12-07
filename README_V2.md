# Sistema Inteligente de Detección de Fraudes Bancarios

> **Versión 2 — Documentación de Ingeniería**

---

## 1. Resumen Ejecutivo

Sistema full-stack de detección de fraudes en transacciones bancarias en tiempo real, construido con **Angular 17** (frontend), **FastAPI** (backend), **PostgreSQL 16** (persistencia), **Scikit-learn** (Machine Learning) y **Docker Compose** (infraestructura). Desarrollado mediante orquestación multi-agente con OpenCode (Software Architect, Backend, Frontend, ML, Database, DevOps, QA).

**Capacidades:**
- Análisis de transacciones en tiempo real con scoring de riesgo (0–1).
- Clasificación automática: `approved` / `suspicious` / `fraudulent`.
- Generación de alertas con severidad y asignación a analistas.
- Dashboard con KPIs, tendencias y métricas del modelo.
- Versionado y monitoreo de modelos ML.
- Auditoría completa de acciones.

---

## 2. Arquitectura del Sistema

### 2.1 Vista de alto nivel

```
┌─────────────┐     REST/JSON     ┌─────────────┐     SQLAlchemy     ┌──────────────┐
│   Angular   │ ◄──────────────► │   FastAPI   │ ◄───────────────► │  PostgreSQL  │
│  (Nginx)    │   JWT Bearer     │  (Uvicorn)  │                   │   (pgdata)   │
│  :4200      │                  │   :8000     │                   │   :5432      │
└─────────────┘                  └──────┬──────┘                   └──────────────┘
                                       │
                                       │ in-process
                                       ▼
                                ┌─────────────┐
                                │  ML Engine  │
                                │ (joblib)    │
                                │ Gradient    │
                                │ Boosting    │
                                └─────────────┘
```

### 2.2 Estructura del repositorio

```
app-fraude/
├── backend/                    # Python FastAPI
│   ├── app/
│   │   ├── api/v1/            # Routers REST (auth, transactions, fraud, alerts, ml, dashboard, audit, users)
│   │   ├── core/              # config, security (JWT/bcrypt), database (engine, session)
│   │   ├── ml/                # features, synthetic, train, inference, model_registry
│   │   ├── models/            # SQLAlchemy ORM (7 entidades)
│   │   ├── repositories/      # Data Access Layer
│   │   ├── schemas/           # Pydantic DTOs
│   │   └── services/          # Business logic
│   ├── alembic/               # Migraciones de BD
│   ├── models/                # Artefactos ML (.joblib, metadata)
│   ├── data/                  # Dataset sintético (CSV)
│   ├── tests/                 # Pytest (6 tests)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                  # Angular 17
│   ├── src/app/
│   │   ├── core/              # services, guards, interceptor, models
│   │   ├── features/          # login, dashboard, operations, detail, alerts, ml, reports
│   │   └── shared/            # layout, pagination, risk-badge
│   ├── Dockerfile
│   └── nginx.conf
├── docs/                      # architecture, api-contracts, data-model, ml-results
├── docker-compose.yml
├── .env.example
├── README.md
└── README_V2.md
```

### 2.3 Stack tecnológico

| Capa | Tecnologías |
|---|---|
| Frontend | Angular 17 (standalone components), TypeScript 5.4, RxJS 7.8, Chart.js 4.4, ng2-charts 5 |
| Backend | Python 3.11, FastAPI 0.115, Uvicorn 0.30, Pydantic 2.9, SQLAlchemy 2.0, Alembic 1.13 |
| ML | Scikit-learn 1.5, NumPy 2.1, Joblib 1.4 |
| Base de datos | PostgreSQL 16, psycopg 3.2 |
| Infraestructura | Docker 29, Docker Compose, Nginx (Alpine) |
| Pruebas | Pytest 8.3, httpx 0.27 |

---

## 3. Modelo de Datos (PostgreSQL)

### 3.1 Entidades y relaciones

```
users 1──* audit_logs
users 1──* alerts (assigned_to)
transactions 1──* fraud_analyses
transactions 1──* alerts
fraud_analyses 1──* alerts (fraud_analysis_id)
model_versions 1──* model_trainings
```

### 3.2 Esquema principal

| Tabla | Campos clave | Tipo |
|---|---|---|
| `users` | id (UUID), username, email, password_hash, role, is_active, created_at | UUID, VARCHAR, TIMESTAMPTZ |
| `transactions` | id, external_transaction_id (UNIQUE), customer_id, amount (NUMERIC 18,2), currency, transaction_type, transaction_date, country, device_id, status | UUID, VARCHAR, NUMERIC, TIMESTAMPTZ |
| `fraud_analyses` | id, transaction_id (FK), model_version, risk_score (NUMERIC 5,4), risk_level, prediction, analysis_details (JSONB), processing_time_ms | UUID, NUMERIC, JSONB |
| `alerts` | id, transaction_id (FK), fraud_analysis_id (FK), severity, description, status, assigned_to (FK→users), created_at | UUID, VARCHAR, TIMESTAMPTZ |
| `model_versions` | id, model_name, version, algorithm, precision, recall, accuracy, f1_score, false_positive_rate, training_date, model_path, is_active | UUID, NUMERIC, TIMESTAMPTZ |
| `model_trainings` | id, model_version_id (FK, nullable), dataset_name, dataset_size, training_status, metrics (JSONB), started_at, completed_at | UUID, INTEGER, JSONB |
| `audit_logs` | id, user_id (FK, nullable), action, entity_type, entity_id (UUID), details (JSONB), created_at | UUID, VARCHAR, JSONB |

### 3.3 Índices

- `transactions`: customer_id, transaction_date, status, external_transaction_id
- `fraud_analyses`: transaction_id, created_at
- `alerts`: status, severity, created_at
- `audit_logs`: user_id, created_at, entity_type

---

## 4. API REST (FastAPI)

### 4.1 Estructura de rutas

Base URL: `/api/v1`

| Router | Prefijo | Endpoints clave |
|---|---|---|
| auth | `/auth` | login, register, me |
| users | `/users` | CRUD (admin) |
| transactions | `/transactions` | create, list, get, detail, history |
| fraud | `/fraud` | analyze, get analysis |
| alerts | `/alerts` | list, get, update, by-transaction |
| dashboard | `/dashboard` | summary, trends |
| ml | `/ml` | models, active, train, trainings, metrics, predict |
| audit | `/audit-logs` | list |

### 4.2 Autenticación y autorización

- **JWT Bearer** con algoritmo HS256.
- Token contiene `sub` (user_id) y `role`.
- Expiración configurable (`JWT_ACCESS_TOKEN_EXPIRE_MINUTES`).
- Roles: `admin`, `analyst`, `viewer`.
- Passwords hasheados con bcrypt (passlib).
- CORS configurado por `BACKEND_CORS_ORIGINS`.

### 4.3 Validación y serialización

- Pydantic v2 para schemas de request/response.
- Validación automática en cada endpoint.
- Serialización de UUID, Decimal, datetime.

---

## 5. Motor de Machine Learning

### 5.1 Pipeline completo

```
Transacción recibida
       │
       ▼
┌──────────────┐
│  build_features()  │  ← 10 features (amount, hour, country_risk, device_novelty, ...)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  StandardScaler  │  ← scaler.joblib
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Gradient    │  ← fraud_detection_*.joblib
│  Boosting    │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ predict_proba │  → risk_score (0-1)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Thresholds   │  → approved / suspicious / fraudulent
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Top factors  │  → feature_importances_ (top 5)
└──────────────┘
```

### 5.2 Features (10 variables)

| Feature | Descripción | Fuente |
|---|---|---|
| `amount` | Monto de la transacción | directo |
| `hour` | Hora del día | transaction_date |
| `dayofweek` | Día de la semana | transaction_date |
| `country_risk` | Riesgo del país (0.1–0.95) | mapa COUNTRY_RISK_MAP |
| `device_novelty` | Dispositivo nuevo (0/1) | historial del cliente |
| `frequency_count` | Tx en últimas 24h | historial |
| `avg_amount` | Promedio histórico del cliente | historial (o monto actual si no hay historial) |
| `time_since_last_tx` | Horas desde última tx | historial |
| `deviation_from_avg` | amount − avg_amount | calculado |
| `transaction_type_encoded` | Tipo de operación (0–7) | encoding ordinal |

### 5.3 Generación de datos sintéticos

- **10,000 transacciones**, ~5% fraude.
- 15 clientes con 1–700 tx cada uno.
- Montos: distribución log-normal.
- Países: pesos (US/GB/DE frecuentes; RU/NG/VE/PK raros y de alto riesgo).
- Dispositivos: 75% reutilizados, 25% nuevos.
- **Labeling**: score latente (monto + país + dispositivo + hora + frecuencia + desviación + tipo + tiempo) + ruido gaussiano. Percentil 95 → fraude.

### 5.4 Algoritmos evaluados

| Algoritmo | Configuración | F1 (test) |
|---|---|---:|
| Random Forest | 200 árboles, balanced | 0.7033 |
| Isolation Forest | 200 árboles, contamination=0.05 | 0.2011 |
| Logistic Regression | max_iter=1000, balanced | 0.4545 |
| **Gradient Boosting** | 200 estimadores | **0.7310** |

**Selección**: mayor F1-Score → Gradient Boosting.

### 5.5 Métricas del modelo activo

| Métrica | Valor |
|---|---:|
| Precision | 0.7423 |
| Recall | 0.7200 |
| Accuracy | 0.9735 |
| F1-Score | 0.7310 |
| FPR | 0.0132 |

### 5.6 Persistencia y versionado

- Artefactos en `backend/models/`: `fraud_detection_1.0.0-<timestamp>.joblib`, `scaler.joblib`, `model_metadata.json`.
- `ModelVersion` en BD: algoritmo, métricas, ruta, `is_active`.
- `ModelTraining` en BD: dataset, estado, métricas, timestamps.
- Carga en memoria al arrancar (`ensure_model()`). No se reentrena por transacción.

### 5.7 Explicabilidad

- Gradient Boosting / RF: `feature_importances_` (top 5).
- Logistic Regression: `coef_` (top 5 por valor absoluto).
- Fallback SHAP si disponible.
- Último recurso: orden por valor absoluto de la feature.

---

## 6. Flujo de detección de fraude (end-to-end)

```
1. POST /api/v1/transactions (validación Pydantic)
2. Recuperar historial del cliente (TransactionRepository.recent_for_customer)
3. build_features(tx, history) → 10 features
4. _ensure_model_version() → cargar/crear ModelVersion
5. predict(features) → risk_score + risk_level + factors
6. Actualizar status de la transacción
7. Crear FraudAnalysis en PostgreSQL
8. Si suspicious/fraudulent → crear Alert (severidad por score)
9. Registrar AuditLog
10. Retornar transacción con análisis
```

### Umbrales de clasificación

| Rango de score | Clasificación |
|---|---|
| < 0.4 | approved |
| 0.4 – 0.699 | suspicious |
| ≥ 0.7 | fraudulent |

Configurables vía `RISK_THRESHOLD_SUSPICIOUS` y `RISK_THRESHOLD_FRAUDULENT` en `.env`.

---

## 7. Frontend (Angular 17)

### 7.1 Arquitectura

- **Standalone components** (sin NgModule).
- **Reactive Forms** para formularios.
- **HTTP Interceptor** para JWT.
- **Auth Guard** para rutas protegidas.
- **Services** para comunicación con FastAPI.

### 7.2 Pantallas

| Ruta | Componente | Funcionalidad |
|---|---|---|
| `/login` | LoginComponent | Autenticación JWT |
| `/dashboard` | DashboardComponent | KPIs, gráficos, métricas del modelo |
| `/operations` | OperationsComponent | Listado, filtros, creación de transacciones |
| `/operations/:id` | TransactionDetailComponent | Detalle, análisis, alertas, historial |
| `/alerts` | AlertsComponent | Gestión de alertas (estado, asignación) |
| `/ml` | MlPanelComponent | Modelos, entrenamiento, métricas, predicción |
| `/reports` | ReportsComponent | Logs de auditoría |

### 7.3 Servicios HTTP

- `AuthService` — login, token, currentUser
- `TransactionService` — CRUD, list, detail, history
- `FraudService` — analyze
- `AlertService` — list, update, by-transaction
- `DashboardService` — summary, trends
- `MlService` — models, active, train, trainings, metrics, predict
- `AuditService` — list

---

## 8. Seguridad

| Mecanismo | Implementación |
|---|---|
| Autenticación | JWT Bearer (HS256) |
| Autorización | Roles (admin, analyst, viewer) |
| Hash de contraseñas | bcrypt (passlib) |
| Validación de entrada | Pydantic v2 |
| Protección SQL injection | SQLAlchemy ORM (parameterized queries) |
| CORS | Configurable por entorno |
| Auditoría | AuditLog por cada acción relevante |
| Secretos | Variables de entorno (.env), no hardcodeados |

---

## 9. Infraestructura (Docker Compose)

### 9.1 Servicios

```yaml
services:
  db:        # PostgreSQL 16
  backend:   # FastAPI (Uvicorn) + ML
  frontend:  # Angular (Nginx)
```

### 9.2 Configuración

- **Red interna**: `fraudnet` (bridge).
- **Volúmenes persistentes**: `pgdata` (PostgreSQL), `modeldata` (artefactos ML).
- **Healthchecks**: db (pg_isready), backend (curl /health), frontend (wget).
- **Dependencias**: backend espera db healthy; frontend espera backend healthy.
- **Variables de entorno**: `.env` (no se commitea, solo `.env.example`).

### 9.3 Comandos

```bash
docker compose up --build -d          # levantar
docker compose ps                     # estado
docker compose logs -f backend        # logs
docker compose exec backend pytest -q  # pruebas
docker compose exec backend alembic upgrade head  # migraciones
docker compose down                   # parar (conserva datos)
docker compose down -v                # parar + borrar datos
```

### 9.4 Dockerfiles

- **Backend**: multi-stage (builder + runtime), Python 3.11-slim, libpq-dev, curl.
- **Frontend**: multi-stage (Node 20 build + Nginx Alpine), SPA fallback routing, proxy /api a backend.

---

## 10. Pruebas

### 10.1 Suite de backend (Pytest)

| Test | Descripción |
|---|---|
| `test_auth.py` | Login, token, perfil |
| `test_transactions.py` | Crear, listar, detalle, historial |
| `test_fraud.py` | Análisis de transacción |
| `test_ml.py` | Modelos, métricas, predicción, entrenamiento |

**Resultado**: 6/6 passed.

### 10.2 Aislamiento de pruebas

- `conftest.py` fuerza `DATABASE_URL` a SQLite (no afecta producción).
- `MODEL_DIR` se redirige a directorio temporal (no clobbera modelo de producción).
- `JWT_SECRET_KEY` de test.

### 10.3 Verificación manual

- Login vía UI y API.
- Creación de transacciones (aprobadas y fraudulentas).
- Generación de alertas.
- Dashboard con datos reales.
- Panel ML con entrenamiento y métricas.

---

## 11. Cómo hacer crecer la aplicación

### 11.1 Backend
- Nuevos endpoints en `backend/app/api/v1/` + registro en `router.py`.
- Nuevos servicios en `backend/app/services/`.
- Nuevas entidades: modelo SQLAlchemy + migración Alembic.
- Integrar nuevos modelos ML en `backend/app/ml/`.

### 11.2 Frontend
- Nuevas pantallas en `frontend/src/app/features/`.
- Servicios HTTP en `core/services/`.
- Modelos en `core/models/index.ts`.
- Rutas en `app.routes.ts`.

### 11.3 Machine Learning
- Nuevas features en `features.py` (`FEATURE_COLUMNS`).
- Más patrones en `synthetic.py`.
- Nuevos algoritmos en `train.py`.
- Ajustar umbrales en `.env`.

### 11.4 Infraestructura
- Agregar servicios en `docker-compose.yml` (Redis, Celery, MLflow).
- Variables de entorno en `.env.example`.
- Healthchecks y dependencias.

### 11.5 Buenas prácticas
- Respetar contratos en `docs/api-contracts.md`.
- Documentar decisiones en `docs/`.
- No almacenar credenciales en código.
- Usar migraciones Alembic para cambios de esquema.
- Mantener tests actualizados.

---

## 12. Solución de problemas

| Problema | Solución |
|---|---|
| `relation "users" does not exist` | `docker compose exec backend alembic upgrade head` o reiniciar backend |
| Puerto ocupado | Cambiar puerto en `docker-compose.yml` |
| Frontend no carga | Verificar `docker compose logs frontend` y backend healthy |
| Login falla | Verificar usuarios: `docker compose exec db psql -U fraud_user -d fraud_db -c "SELECT * FROM users;"` |
| Modelo no disponible | `docker compose exec backend python -m app.ml.train` o vía API `/ml/train` |
| Tests fallan localmente | Usar Docker: `docker compose exec backend pytest -q` |

---

## 13. Seguridad

| Mecanismo | Implementación |
|---|---|
| Autenticación | JWT Bearer (HS256) |
| Autorización | Roles (admin, analyst, viewer) |
| Hash de contraseñas | bcrypt (passlib) |
| Validación de entrada | Pydantic v2 |
| Protección SQL injection | SQLAlchemy ORM (queries parametrizadas) |
| CORS | Configurable por entorno |
| Auditoría | AuditLog por cada acción relevante |
| Secretos | Variables de entorno (.env), no hardcodeados |

---

## 14. Agentes OpenCode

Los agentes especializados están definidos en `.opencode/agents/`:

- `software-architect.md` — arquitectura y contratos
- `backend-developer.md` — FastAPI, servicios, endpoints
- `frontend-developer.md` — Angular, componentes, servicios
- `ml-engineer.md` — datos, entrenamiento, inferencia
- `database-engineer.md` — modelos, migraciones, índices
- `devops-engineer.md` — Docker, compose, infraestructura
- `qa-engineer.md` — pruebas, revisión, calidad

---

## 15. Documentación adicional

- `docs/architecture.md` — arquitectura general
- `docs/api-contracts.md` — contratos REST
- `docs/data-model.md` — modelo de datos
- `docs/implementation-plan.md` — plan de implementación
- `docs/ml-results.md` — resultados del modelo

---

## 16. Licencia y créditos

Proyecto desarrollado como sistema inteligente de detección de fraudes bancarios (2026). Stack: Angular, FastAPI, PostgreSQL, Scikit-learn, Docker Compose. Orquestación multi-agente con OpenCode.

---

**Estado final**: Sistema integrado, funcional, testeado y dockerizado. Listo para producción (con ajustes de secretos y configuración).