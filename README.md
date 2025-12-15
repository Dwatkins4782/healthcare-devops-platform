# Healthcare AI/ML DevOps Platform

> **Production-grade DevOps infrastructure for healthcare intelligence AI/ML workloads with Kubernetes, compliance automation, and VM migration capabilities**

## 🏥 Overview

This project demonstrates enterprise DevOps practices for a healthcare intelligence company specializing in AI/ML solutions. It showcases VM-to-Kubernetes migration, automated infrastructure provisioning, distributed AI/ML workload deployment, and compliance-focused security controls (HIPAA, HiTrust, SOC2).

### Key Capabilities

- ✅ **VM-to-Kubernetes Migration**: Automated tools and playbooks for migrating legacy VM workloads to containerized Kubernetes environments
- ✅ **Infrastructure as Code**: Terraform modules for AWS/Azure/GCP with compliance controls built-in
- ✅ **AI/ML Workload Support**: Kubernetes deployments for Spark, TensorFlow, distributed training, and inference services
- ✅ **Security & Compliance**: Encryption at rest/transit, audit logging, network policies, RBAC, vulnerability scanning
- ✅ **CI/CD Automation**: GitHub Actions pipelines with security gates, automated testing, and blue/green deployments
- ✅ **Observability**: Prometheus, Grafana, distributed tracing for ML model monitoring and performance metrics

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Healthcare Cloud Platform                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  AI/ML       │  │  Spark       │  │  Inference   │          │
│  │  Training    │  │  Analytics   │  │  Services    │          │
│  │  (TF/PyTorch)│  │  Jobs        │  │  (REST API)  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         │                  │                  │                  │
│         └──────────────────┴──────────────────┘                  │
│                            │                                      │
│              ┌─────────────▼─────────────┐                       │
│              │   Kubernetes Cluster      │                       │
│              │   (EKS/AKS/GKE)          │                       │
│              │   - Pod Security         │                       │
│              │   - Network Policies     │                       │
│              │   - RBAC                 │                       │
│              └───────────────────────────┘                       │
│                            │                                      │
│         ┌──────────────────┼──────────────────┐                 │
│         │                  │                  │                  │
│  ┌──────▼──────┐  ┌───────▼────────┐  ┌─────▼─────┐           │
│  │ Prometheus  │  │ CloudWatch/    │  │ Audit     │           │
│  │ Monitoring  │  │ Azure Monitor  │  │ Logs      │           │
│  └─────────────┘  └────────────────┘  └───────────┘           │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
healthcare-devops-platform/
├── terraform/                          # Infrastructure as Code
│   ├── aws/                           # AWS EKS cluster
│   ├── azure/                         # Azure AKS cluster
│   └── modules/                       # Reusable modules
│       ├── kubernetes-cluster/        # K8s cluster setup
│       ├── networking/                # VPC, subnets, security groups
│       ├── compliance/                # Encryption, audit logs
│       └── monitoring/                # CloudWatch, Azure Monitor
│
├── kubernetes/                        # Kubernetes manifests
│   ├── ai-ml-workloads/              # AI/ML deployments
│   │   ├── tensorflow-training/      # Distributed TF training
│   │   ├── inference-service/        # Model inference API
│   │   └── spark-jobs/               # Spark analytics
│   ├── security/                     # Network policies, RBAC
│   └── monitoring/                   # Prometheus, Grafana
│
├── vm-migration/                     # VM to K8s migration tools
│   ├── scripts/                      # Python automation scripts
│   │   ├── vm-inventory.py          # Scan and catalog VMs
│   │   ├── containerize.py          # Convert apps to containers
│   │   └── migrate.py               # Orchestrate migration
│   ├── playbooks/                    # Migration playbooks
│   └── docs/                         # Migration guides
│
├── ci-cd/                            # CI/CD pipelines
│   ├── .github/workflows/            # GitHub Actions
│   │   ├── security-scan.yml        # Vulnerability scanning
│   │   ├── compliance-check.yml     # SOC2/HIPAA validation
│   │   └── deploy.yml               # Blue/green deployments
│   └── scripts/                      # Deployment automation
│
├── monitoring/                       # Observability stack
│   ├── prometheus/                   # Prometheus configs
│   ├── grafana/                      # Dashboards for ML metrics
│   └── alerts/                       # Alert rules
│
├── docs/                             # Documentation
│   ├── architecture.md              # System architecture
│   ├── compliance.md                # HIPAA, SOC2, HiTrust
│   ├── vm-migration-guide.md        # Migration procedures
│   └── runbooks/                    # Operational runbooks
│
└── scripts/                          # Automation scripts
    ├── setup-local-env.sh           # Local development setup
    └── deploy-infrastructure.sh     # Infrastructure deployment
```

---

## 🚀 Quick Start

### Prerequisites

- **Cloud CLI**: AWS CLI, Azure CLI, or gcloud SDK
- **Kubernetes**: kubectl, helm
- **IaC**: Terraform >= 1.5.0
- **Container**: Docker Desktop or Podman
- **Python**: Python 3.11+ (for migration scripts)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd healthcare-devops-platform

# Install dependencies
pip install -r requirements.txt

# Configure cloud credentials
aws configure  # For AWS
# OR
az login       # For Azure
```

### 2. Deploy Infrastructure

```bash
# Initialize Terraform
cd terraform/aws  # or terraform/azure
terraform init
terraform plan
terraform apply -auto-approve

# Export kubeconfig
aws eks update-kubeconfig --name healthcare-ml-cluster --region us-east-1
# OR
az aks get-credentials --resource-group healthcare-rg --name healthcare-ml-cluster
```

### 3. Deploy AI/ML Workloads

```bash
# Deploy monitoring first
kubectl apply -k kubernetes/monitoring/

# Deploy AI/ML services
kubectl apply -k kubernetes/ai-ml-workloads/

# Verify deployments
kubectl get pods -n ml-workloads
kubectl get pods -n monitoring
```

### 4. Run VM Migration (Example)

```bash
cd vm-migration/scripts

# Inventory existing VMs
python vm-inventory.py --cloud aws --region us-east-1 --output inventory.json

# Analyze and containerize
python containerize.py --input inventory.json --vm-id i-1234567890abcdef0

# Execute migration
python migrate.py --config migration-config.yaml
```

---

## 🔒 Security & Compliance

### HIPAA Compliance Controls

- **Encryption**: AES-256 at rest, TLS 1.2+ in transit
- **Access Control**: RBAC with least privilege, MFA enforced
- **Audit Logging**: CloudTrail/Azure Activity Logs with 7-year retention
- **Network Isolation**: Private subnets, security groups, network policies
- **Data Masking**: PII/PHI redaction in logs and monitoring

### SOC2 & HiTrust

- Automated vulnerability scanning (Trivy, Snyk)
- Secrets management (AWS Secrets Manager, Azure Key Vault)
- Infrastructure drift detection
- Change management workflows
- Disaster recovery (RTO: 4h, RPO: 1h)

### Security Tooling

```bash
# Scan container images
trivy image tensorflow/tensorflow:latest-gpu

# Kubernetes security audit
kubectl kube-bench run --targets master,node

# Check for misconfigurations
checkov -d terraform/
```

---

## 📊 Monitoring & Observability

### ML Model Metrics

- **Training Metrics**: Loss, accuracy, convergence rates
- **Inference Latency**: p50, p95, p99 response times
- **Resource Utilization**: GPU/CPU usage, memory, network I/O
- **Data Quality**: Input validation, drift detection

### Access Grafana Dashboards

```bash
kubectl port-forward -n monitoring svc/grafana 3000:80

# Default credentials: admin / <retrieve from secret>
kubectl get secret -n monitoring grafana -o jsonpath='{.data.admin-password}' | base64 -d
```

### Alerting Rules

- Pod crash loops > 3 in 5 minutes
- GPU utilization > 90% for 10 minutes
- Model inference latency > 500ms (p95)
- Disk space < 10% available

---

## 🔄 VM Migration Guide

### Migration Phases

**Phase 1: Discovery**
- Inventory VMs, dependencies, and resource requirements
- Identify stateful vs. stateless workloads
- Assess network connectivity and security groups

**Phase 2: Containerization**
- Create Dockerfiles for legacy applications
- Build and test container images
- Migrate data to persistent volumes or cloud storage

**Phase 3: Deployment**
- Create Kubernetes manifests (Deployments, Services, ConfigMaps)
- Apply network policies and RBAC
- Execute blue/green deployment

**Phase 4: Validation**
- Run integration tests
- Performance benchmarking
- Security scanning and compliance validation

**Phase 5: Decommission**
- Migrate DNS/load balancer traffic
- Monitor for 48 hours
- Terminate legacy VMs

See [docs/vm-migration-guide.md](docs/vm-migration-guide.md) for detailed procedures.

---

## 🤖 AI/ML Workload Examples

### TensorFlow Distributed Training

```bash
kubectl apply -f kubernetes/ai-ml-workloads/tensorflow-training/
kubectl logs -n ml-workloads -l app=tensorflow-training -f
```

### Spark Analytics Job

```bash
helm install spark-analytics bitnami/spark \
  --namespace ml-workloads \
  --values kubernetes/ai-ml-workloads/spark-jobs/values.yaml
```

### Inference Service (REST API)

```bash
kubectl apply -f kubernetes/ai-ml-workloads/inference-service/
kubectl port-forward -n ml-workloads svc/inference-api 8080:80

# Test inference
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"data": [1.0, 2.0, 3.0, 4.0]}'
```

---

## 🛠️ CI/CD Pipeline

### GitHub Actions Workflow

```yaml
# Automated on every push to main
1. Security Scan: Trivy, Snyk, SAST (SonarQube)
2. Compliance Check: Policy validation (OPA), HIPAA controls
3. Build & Test: Container build, unit tests, integration tests
4. Deploy to Staging: Blue/green deployment to staging cluster
5. Smoke Tests: Automated health checks
6. Promote to Production: Manual approval gate → production deployment
```

### Trigger Deployment

```bash
git add .
git commit -m "feat: add new ML model endpoint"
git push origin main

# Monitor pipeline
gh workflow view deploy.yml --web
```

---

## 📝 Key Technologies

### Infrastructure
- **IaC**: Terraform (AWS, Azure, GCP modules)
- **Container Orchestration**: Kubernetes (EKS, AKS, GKE)
- **Service Mesh**: Istio (optional, for advanced traffic management)

### AI/ML Frameworks
- **Training**: TensorFlow, PyTorch, Azure OpenAI
- **Distributed Computing**: Apache Spark, Dask
- **Inference**: TensorFlow Serving, TorchServe, ONNX Runtime

### Observability
- **Metrics**: Prometheus, CloudWatch, Azure Monitor
- **Visualization**: Grafana
- **Logging**: ELK Stack, CloudWatch Logs, Azure Log Analytics
- **Tracing**: Jaeger, AWS X-Ray

### Security
- **Secrets**: AWS Secrets Manager, Azure Key Vault, HashiCorp Vault
- **Scanning**: Trivy, Snyk, Aqua Security
- **Policy**: Open Policy Agent (OPA), Kyverno

---

## 🧪 Testing

### Run Unit Tests

```bash
pytest vm-migration/scripts/tests/
pytest kubernetes/ai-ml-workloads/inference-service/tests/
```

### Infrastructure Tests

```bash
cd terraform/aws
terraform plan -out=plan.tfplan
terraform show -json plan.tfplan | tflint
```

### Kubernetes Validation

```bash
kubeval kubernetes/ai-ml-workloads/**/*.yaml
kube-score score kubernetes/ai-ml-workloads/**/*.yaml
```

---

## 📚 Documentation

- **[Architecture Overview](docs/architecture.md)**: System design and component interactions
- **[Compliance Guide](docs/compliance.md)**: HIPAA, SOC2, HiTrust requirements
- **[VM Migration Guide](docs/vm-migration-guide.md)**: Step-by-step migration procedures
- **[Runbooks](docs/runbooks/)**: Operational procedures for incidents and maintenance

---

## 🤝 Contributing

This project demonstrates enterprise DevOps practices. To contribute:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-capability`
3. Commit changes: `git commit -am 'Add new capability'`
4. Push to branch: `git push origin feature/new-capability`
5. Submit a pull request

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details

---

## 🙋 Support

For questions or issues:
- **Documentation**: Check [docs/](docs/) directory
- **Issues**: Open a GitHub issue
- **Runbooks**: See [docs/runbooks/](docs/runbooks/) for operational procedures

---

**Built with ❤️ for Healthcare Intelligence DevOps**
