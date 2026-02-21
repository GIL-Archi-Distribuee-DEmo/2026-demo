# Architecture Distribuée - Microservices Agricoles

Solution complète d'architecture microservices pour la gestion de produits agricoles et fournisseurs.

## 📋 Vue d'Ensemble

Cette solution implémente :
- **FastAPI** : Framework pour les microservices
- **gRPC** : Communication inter-services synchrone
- **GraphQL** : API Gateway pour clients externes
- **Apache Kafka** : Communication asynchrone événementielle
- **OpenTelemetry** : Observabilité complète (traces, métriques, logs)
- **Kubernetes** : Orchestration de conteneurs
- **Podman** : Conteneurisation (remplace Docker)

## 🏗️ Architecture

```
┌─────────────────┐
│  Client         │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│  API Gateway (GraphQL)  │
└────────┬────────────────┘
         │ gRPC
    ┌────┴────┐
    ▼         ▼
┌──────────┐ ┌──────────────┐
│ Products │ │  Suppliers   │
│ Service  │ │  Service     │
└────┬─────┘ └─────┬────────┘
     │             │
     │    Kafka    │
     └──────┬──────┘
            │
     ┌──────▼──────┐
     │ Observability│
     │  (OTEL)      │
     └──────────────┘
```

## 🚀 Démarrage Rapide

### Prérequis

- Podman & Podman Compose
- Python 3.11+
- Node.js (pour génération proto)
- Minikube ou Kind (pour Kubernetes local)

### 1. Génération des fichiers gRPC

```bash
# Installer grpcio-tools
pip install grpcio-tools

# Générer les fichiers Python depuis les protos
python -m grpc_tools.protoc \
    -I./protos \
    --python_out=./protos \
    --grpc_python_out=./protos \
    ./protos/product.proto ./protos/supplier.proto
```

### 2. Lancement avec Podman Compose

```bash
cd docker-compose
podman compose up --build
```

Les services seront disponibles sur :
- **API Gateway** (GraphQL): http://localhost:8080/graphql
- **Products Service**: http://localhost:8000
- **Suppliers Service**: http://localhost:8001
- **Kafka UI (AKHQ)**: http://localhost:8085
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **Jaeger**: http://localhost:16686

### 3. Test de l'API GraphQL

Accédez à http://localhost:8080/graphql pour ouvrir le playground GraphQL.

#### Créer un fournisseur :

```graphql
mutation {
  createSupplier(input: {
    name: "Ferme Bio du Terroir"
    address: "123 Route de la Campagne, 75001 Paris"
    contact: "+33 1 23 45 67 89"
    email: "contact@ferme-bio.fr"
  }) {
    id
    name
    email
  }
}
```

#### Créer un produit :

```graphql
mutation {
  createProduct(input: {
    name: "Tomates Bio"
    category: "Légumes"
    price: 3.50
    supplierId: "ID_DU_FOURNISSEUR"
  }) {
    id
    name
    price
    supplier {
      name
    }
  }
}
```

#### Lister les produits :

```graphql
query {
  products(limit: 10) {
    id
    name
    category
    price
    supplier {
      name
      email
    }
  }
}
```

## 🐳 Déploiement Kubernetes

### Avec Minikube

```bash
# Démarrer Minikube
minikube start --cpus 4 --memory 8192

# Activer l'ingress
minikube addons enable ingress

# Construire les images dans Minikube
# Si vous utilisez Minikube's Docker daemon:
# eval $(minikube docker-env)

# Avec podman, vous pouvez build localement et pousser vers un registre local ou utiliser 'minikube image build' :
# cd products-service && podman build -t products-service:latest .
# cd ../suppliers-service && podman build -t suppliers-service:latest .
# cd ../api-gateway && podman build -t api-gateway:latest .

# Déployer sur Kubernetes
kubectl apply -f kubernetes/

# Vérifier les pods
kubectl get pods -n agricultural-system

# Port-forward pour accès local
kubectl port-forward -n agricultural-system svc/api-gateway 8080:8080
```

### Accès aux Services

```bash
# API Gateway
kubectl port-forward -n agricultural-system svc/api-gateway 8080:8080

# Grafana
kubectl port-forward -n agricultural-system svc/grafana 3000:3000

# Jaeger
kubectl port-forward -n agricultural-system svc/jaeger 16686:16686

# Prometheus
kubectl port-forward -n agricultural-system svc/prometheus 9090:9090
```

## 📊 Observabilité

### Métriques (Prometheus + Grafana)

1. Accédez à Grafana : http://localhost:3000
2. Login : admin/admin
3. Dashboards disponibles :
   - Application Overview
   - Service Mesh
   - Kafka Metrics
   - Database Performance

### Traces (Jaeger)

1. Accédez à Jaeger : http://localhost:16686
2. Sélectionnez un service (products-service, suppliers-service, api-gateway)
3. Visualisez les traces distribuées

### Métriques clés monitorées :

- **RED Metrics** : Rate, Errors, Duration
- **Golden Signals** : Latence, Trafic, Erreurs, Saturation
- **Custom Metrics** : 
  - Nombre de produits créés
  - Nombre de fournisseurs actifs
  - Latence des requêtes gRPC
  - Consumer lag Kafka

## 🧪 Tests

### Tests Unitaires

```bash
cd products-service
pip install -r requirements.txt
pytest tests/
```

### Tests d'Intégration

```bash
# Avec services en cours d'exécution
cd tests
pytest test_integration.py -v
```

### Tests de Performance (Locust)

```bash
pip install locust
locust -f tests/load_test.py --host http://localhost:8080
```

## 📁 Structure du Projet

```
agricultural-microservices/
├── products-service/          # Microservice Produits
│   ├── app/
│   │   ├── models.py         # Modèles SQLAlchemy
│   │   ├── database.py       # Configuration DB
│   │   ├── grpc/             # Serveur gRPC
│   │   ├── kafka/            # Consumer Kafka
│   │   └── services/         # Logique métier
│   ├── Dockerfile
│   └── requirements.txt
├── suppliers-service/         # Microservice Fournisseurs
│   ├── app/
│   │   ├── models.py
│   │   ├── database.py
│   │   ├── grpc/
│   │   ├── kafka/            # Producer Kafka
│   │   └── services/
│   ├── Dockerfile
│   └── requirements.txt
├── api-gateway/              # Gateway GraphQL
│   ├── app/
│   │   ├── schema.py         # Schéma GraphQL
│   │   └── grpc_clients.py   # Clients gRPC
│   ├── Dockerfile
│   └── requirements.txt
├── protos/                   # Définitions Protocol Buffers
│   ├── product.proto
│   └── supplier.proto
├── kubernetes/               # Manifestes K8s
│   ├── 00-namespace.yaml
│   ├── 01-configmaps.yaml
│   ├── 02-pvcs.yaml
│   ├── 03-products-db.yaml
│   ├── 04-products-service.yaml
│   └── 10-ingress.yaml
├── docker-compose/           # Orchestration locale
│   └── docker-compose.yml
└── observability/            # Configuration observabilité
    ├── otel-collector-config.yaml
    ├── prometheus.yml
    └── grafana/
```

## 🔧 Configuration

### Variables d'Environnement

#### Products Service
- `DATABASE_URL`: URL de connexion PostgreSQL
- `KAFKA_BOOTSTRAP_SERVERS`: Adresse du broker Kafka
- `OTEL_EXPORTER_OTLP_ENDPOINT`: Endpoint OTEL Collector

#### Suppliers Service
- Mêmes variables que Products Service

#### API Gateway
- `PRODUCTS_SERVICE_HOST`: Adresse du service Produits
- `SUPPLIERS_SERVICE_HOST`: Adresse du service Fournisseurs
- `OTEL_EXPORTER_OTLP_ENDPOINT`: Endpoint OTEL Collector

## 🐛 Dépannage

### Les services ne démarrent pas

```bash
# Vérifier les logs
podman compose logs -f products-service
podman compose logs -f suppliers-service

# Kubernetes
kubectl logs -n agricultural-system -f deployment/products-service
```

### Kafka ne reçoit pas les messages

```bash
# Vérifier la connexion Kafka
podman exec -it kafka kafka-topics --list --bootstrap-server localhost:9092

# Vérifier les messages dans le topic
podman exec -it kafka kafka-console-consumer \
  --bootstrap-server localhost:9092 \
  --topic fournisseurs-events \
  --from-beginning
```

### Base de données ne se connecte pas

```bash
# Vérifier la connectivité
podman exec -it products-db psql -U postgres -d products_db

# Kubernetes
kubectl exec -it -n agricultural-system products-db-0 -- psql -U postgres -d products_db
```

## 🔧 scripts/rebuild-podman.sh

Un petit helper pour reconstruire et lancer la stack avec Podman (requiert `podman compose`).

Usage rapide :

```bash
# depuis la racine du repo
./scripts/rebuild-podman.sh --no-cache
```

Le script requiert `podman compose` et transmet les options au compose.

## 📝 Bonnes Pratiques Implémentées

- ✅ Database per Service pattern
- ✅ API Gateway pattern
- ✅ Event-Driven Architecture
- ✅ Circuit Breaker (dans les clients gRPC)
- ✅ Health Checks (liveness & readiness)
- ✅ Structured Logging avec trace IDs
- ✅ Distributed Tracing
- ✅ Metrics collection
- ✅ Retry with exponential backoff
- ✅ Resource limits et requests K8s

## 🔐 Sécurité

Pour la production, ajoutez :
- [ ] Authentification JWT au niveau Gateway
- [ ] mTLS entre services
- [ ] Secrets management (Vault, Sealed Secrets)
- [ ] Network Policies Kubernetes
- [ ] Rate limiting
- [ ] Input validation stricte

## 📚 Ressources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [gRPC Python](https://grpc.io/docs/languages/python/)
- [Strawberry GraphQL](https://strawberry.rocks/)
- [Apache Kafka](https://kafka.apache.org/documentation/)
- [OpenTelemetry](https://opentelemetry.io/docs/)
- [Kubernetes](https://kubernetes.io/docs/)

## 👥 Auteurs

Master 1 Génie de l'informatique logicielle - Février 2026

## 📄 Licence

Projet académique
