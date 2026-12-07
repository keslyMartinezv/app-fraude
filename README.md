# Sistema Inteligente de Detección de Fraudes Bancarios

Aplicación full-stack para detectar transacciones bancarias potencialmente fraudulentas en tiempo real, integrando **Angular** (frontend), **FastAPI** (backend), **PostgreSQL** (persistencia), **Scikit-learn** (Machine Learning) y **Docker Compose** (infraestructura).

Desarrollado mediante orquestación multi-agente con OpenCode (Software Architect, Backend, Frontend, ML, Database, DevOps, QA).

---

## 1. Contexto y objetivo

El sistema permite:

- Analizar transacciones financieras.
- Identificar patrones de comportamiento anómalos.
- Calcular puntajes de riesgo (0–1).
- Clasificar operaciones: `approved`, `suspicious`, `fraudulent`.
- Generar alertas automáticas con severidad.
- Visualizar indicadores y gráficos en un dashboard.
- Monitorear métricas del modelo de ML.
- Gestionar historial de análisis y auditoría.
- Proporcionar herramientas para analistas financieros.

Trabaja con **transacciones simuladas** (prototipo). No bloquea transacciones reales ni ejecuta operaciones bancarias sin integración explícita.

---

## 2. Stack tecnológico

| Capa | Tecnologías |
|---|---|
| Frontend | Angular 17 (standalone), TypeScript, RxJS, Chart.js/ng2-charts |
| Backend | Python 3.11, FastAPI, Uvicorn, Pydantic, SQLAlchemy 2.0, Alembic |
| ML | Scikit-learn, NumPy, Joblib (Random Forest, Isolation Forest, Logistic Regression, Gradient Boosting) |
| Base de datos | PostgreSQL 16, psycopg |
| Infraestructura | Docker, Docker Compose, Nginx |
| Pruebas | Pytest, httpx |

---

## 3. Arquitectura

```
app-fraude/
├── backend/                 # FastAPI + ML + persistencia
│   ├── app/
│   │   ├── api/v1/          # Routers REST
│   │   ├── core/            # config, security, db
│   │   ├── ml/              # features, synthetic, train, inference, registry
│   │   ├── models/          # SQLAlchemy ORM
│   │   ├── repositories/    # acceso a datos
│   │   ├── schemas/         # Pydantic DTOs
│   │   └── services/        # lógica de negocio
│   ├── alembic/             # migraciones
│   ├── models/              # artefactos ML (.joblib, metadata)
│   ├── data/                # dataset sintético
│   ├── tests/               # pytest
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                # Angular 17
│   ├── src/app/
│   │   ├── core/            # services, guards, interceptor, models
│   │   ├── features/        # login, dashboard, operations, detail, alerts, ml, reports
│   │   └── shared/          # layout, pagination, risk-badge
│   ├── Dockerfile
│   └── nginx.conf
├── docs/                    # architecture, api-contracts, data-model, ml-results
├── docker-compose.yml
├── .env.example
└── README.md
```

### Flujo de detección de fraude

1. Se recibe una transacción (`POST /api/v1/transactions`).
2. FastAPI valida los datos (Pydantic).
3. Se recupera el contexto histórico del cliente.
4. Se generan las features de análisis.
5. Se ejecuta la inferencia del modelo (Gradient Boosting).
6. Se calcula el `risk_score` (0–1).
7. Se clasifica la operación (`approved` / `suspicious` / `fraudulent`).
8. Se registra el análisis en PostgreSQL (`fraud_analyses`).
9. Se genera una alerta si corresponde (`alerts`).
10. Se actualiza el dashboard.

---

## 4. Cómo arrancar desde cero

### Requisitos
- Docker + Docker Compose
- Puertos libres: `4200`, `8000`, `5432`

### Pasos

```bash
# 1. Clonar / ubicarse en el proyecto
cd C:\Users\Enemyers\Projects\app-fraude

# 2. Crear el archivo de entorno
cp .env.example .env

# 3. Editar .env (cambiar secretos)
#    POSTGRES_PASSWORD, JWT_SECRET_KEY, SECRET_KEY, etc.

# 4. Levantar el stack
docker compose up --build -d

# 5. Verificar servicios
docker compose ps
```

El entrypoint del backend ejecuta automáticamente `alembic upgrade head`. Si necesitas forzarlo:

```bash
docker compose exec backend alembic upgrade head
```

### Acceso

| Servicio | URL |
|---|---|
| Frontend | http://localhost:4200 |
| API / Swagger | http://localhost:8000/docs |
| Health | http://localhost:8000/health |

### Usuarios por defecto (creados al arrancar)

| Usuario | Contraseña | Rol |
|---|---|---|
| admin | admin123 | admin |
| analyst | analyst123 | analyst |
| viewer | viewer123 | viewer |

### Detener

```bash
docker compose down        # conserva datos
docker compose down -v     # ⚠ elimina volúmenes y datos persistidos
```

---

## 5. Ejecutar pruebas

### En contenedor (recomendado)

```bash
docker compose exec backend pytest -q
```

Esperado: `6 passed`.

### Local (si tienes Python 3.11 y dependencias)

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

> Nota: en Windows con políticas de control de aplicaciones, algunas librerías compiladas (pandas, scipy) pueden bloquearse. El entorno Docker (Python 3.11) no tiene este problema.

---

## 6. Funcionamiento de la aplicación

### Dashboard
- Total de transacciones, aprobadas, sospechosas, fraudulentas.
- Porcentaje de riesgo.
- Métricas del modelo (precision, recall, accuracy, F1, FPR).
- Gráfico de tendencias (30 días).

### Operaciones
- Listado paginado de transacciones.
- Filtros por estado y búsqueda por ID/cliente.
- Detalle por transacción (score, factores, historial, alertas).

### Alertas
- Severidad (low/medium/high/critical), estado (open/in_review/resolved/closed).
- Asignación a analista, historial de revisión.

### Panel ML
- Modelos y versiones registradas.
- Entrenamientos ejecutados.
- Métricas y matriz de confusión.
- Predicción manual por features.

### Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/v1/auth/login` | Login (JWT) |
| POST | `/api/v1/transactions` | Crear transacción (dispara análisis) |
| GET | `/api/v1/transactions` | Listar con filtros/paginación |
| GET | `/api/v1/transactions/{id}` | Detalle + análisis + alertas |
| POST | `/api/v1/fraud/analyze` | Analizar transacción |
| GET | `/api/v1/alerts` | Listar alertas |
| PUT | `/api/v1/alerts/{id}` | Actualizar alerta |
| GET | `/api/v1/dashboard/summary` | Resumen del dashboard |
| GET | `/api/v1/dashboard/trends` | Tendencias |
| GET | `/api/v1/ml/models` | Modelos registrados |
| GET | `/api/v1/ml/metrics` | Métricas del modelo activo |
| POST | `/api/v1/ml/train` | Entrenar nuevo modelo |
| POST | `/api/v1/ml/predict` | Predicción manual |

Documentación interactiva: http://localhost:8000/docs

---

## 7. Machine Learning

### Variables (features) utilizadas

1. `amount` — monto de la transacción.
2. `hour` — hora del día.
3. `dayofweek` — día de la semana.
4. `country_risk` — riesgo del país.
5. `device_novelty` — dispositivo nuevo (0/1).
6. `frequency_count` — transacciones en últimas 24 h.
7. `avg_amount` — monto promedio histórico.
8. `time_since_last_tx` — horas desde la última transacción.
9. `deviation_from_avg` — desviación del monto respecto al promedio.
10. `transaction_type_encoded` — tipo de operación codificado.

### Algoritmos evaluados

| Algoritmo | Precision | Recall | Accuracy | F1 | FPR |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.7805 | 0.6400 | 0.9730 | 0.7033 | 0.0095 |
| Isolation Forest | 0.2135 | 0.1900 | 0.9245 | 0.2011 | 0.0368 |
| Logistic Regression | 0.3041 | 0.9000 | 0.8920 | 0.4545 | 0.1084 |
| **Gradient Boosting (seleccionado)** | **0.7423** | **0.7200** | **0.9735** | **0.7310** | **0.0132** |

El modelo activo es **Gradient Boosting Classifier**. Los artefactos se guardan en `backend/models/` y se cargan en memoria al arrancar (sin reentrenar por transacción). La explicabilidad usa `feature_importances_`.

Los resultados detallados están en `docs/ml-results.md`.

---

## 8. Base de datos

### Entidades principales

- **users** — autenticación y roles.
- **transactions** — operaciones financieras.
- **fraud_analyses** — análisis de riesgo por transacción.
- **alerts** — alertas generadas.
- **model_versions** — versiones del modelo ML.
- **model_trainings** — ejecuciones de entrenamiento.
- **audit_logs** — auditoría de acciones.

### Consideraciones
- Montos en `NUMERIC(18,2)`.
- UUID como primary keys.
- Fechas en UTC.
- JSONB para información variable (`analysis_details`, `metrics`).
- Índices en columnas de consulta frecuente.

Migraciones con Alembic: `backend/alembic/versions/0001_initial.py`.

---

## 9. Cómo hacer crecer la aplicación

### Backend
- Agregar nuevos endpoints en `backend/app/api/v1/` y registrarlos en `router.py`.
- Crear servicios en `backend/app/services/` y repositorios en `backend/app/repositories/`.
- Nuevas entidades: agregar modelo SQLAlchemy + migración Alembic.
- Integrar nuevos modelos ML en `backend/app/ml/` y registrar versiones vía `ModelVersion`.

### Frontend
- Nuevas pantallas en `frontend/src/app/features/`.
- Servicios HTTP en `frontend/src/app/core/services/`.
- Modelos en `frontend/src/app/core/models/index.ts`.
- Rutas en `app.routes.ts`.

### Machine Learning
- Agregar variables en `features.py` (`FEATURE_COLUMNS`).
- Generar dataset con más patrones en `synthetic.py`.
- Evaluar nuevos algoritmos en `train.py`.
- Ajustar umbrales en `.env` (`RISK_THRESHOLD_SUSPICIOUS`, `RISK_THRESHOLD_FRAUDULENT`).

### Infraestructura
- Agregar servicios en `docker-compose.yml` (ej. Redis, Celery, MLflow).
- Crear nuevos Dockerfiles si se separan servicios.
- Configurar variables de entorno en `.env.example`.

### Pruebas
- Backend: añadir tests en `backend/tests/`.
- Frontend: configurar Karma/Jasmine (estructura ya creada).
- ML: validar métricas con datasets de referencia.

### Buenas prácticas
- Respetar los contratos en `docs/api-contracts.md`.
- No modificar archivos de otro agente sin coordinación.
- Documentar decisiones en `docs/`.
- No almacenar credenciales en el código.
- Usar migraciones Alembic para cambios de esquema.

---

## 10. Documentación adicional

- `docs/architecture.md` — arquitectura general.
- `docs/api-contracts.md` — contratos REST.
- `docs/data-model.md` — modelo de datos.
- `docs/implementation-plan.md` — plan de implementación.
- `docs/ml-results.md` — resultados del modelo.

---

## 11. Agentes OpenCode

Los agentes especializados están definidos en `.opencode/agents/`:

- `software-architect.md`
- `backend-developer.md`
- `frontend-developer.md`
- `ml-engineer.md`
- `database-engineer.md`
- `devops-engineer.md`
- `qa-engineer.md`

---

**Resultado final:** Sistema integrado de detección de fraudes bancarios con Angular, FastAPI, PostgreSQL, Scikit-learn y Docker Compose, desarrollado mediante equipo de agentes especializados coordinados por OpenCode.