# VM Migration to Kubernetes - Step-by-Step Guide

## Overview

This guide provides detailed procedures for migrating VM-based workloads to Kubernetes on AWS EKS, Azure AKS, or GCP GKE. Healthcare compliance requirements (HIPAA, SOC2) are integrated throughout.

---

## Prerequisites

- [ ] Cloud CLI installed (AWS CLI, Azure CLI, or gcloud)
- [ ] kubectl configured with cluster access
- [ ] Docker or Podman for image building
- [ ] Terraform >= 1.5.0
- [ ] Python 3.11+ with dependencies installed
- [ ] Access to source VMs
- [ ] Target Kubernetes cluster provisioned

---

## Phase 1: Discovery & Assessment

### 1.1 Inventory Existing VMs

Run the VM inventory script to catalog all VMs in your environment:

```bash
cd vm-migration/scripts

# For AWS
python vm-inventory.py \
  --cloud aws \
  --region us-east-1 \
  --output vm-inventory.json

# For Azure
python vm-inventory.py \
  --cloud azure \
  --region eastus \
  --subscription-id <your-subscription-id> \
  --output vm-inventory.json
```

**Output**: `vm-inventory.json` with VM details and migration complexity scores.

### 1.2 Review Migration Assessment

Open the generated `vm-inventory.json` and review:

- **Migration complexity score** (0-10 scale)
- **Recommended strategy**: lift-and-shift, refactor-minimal, or redesign-recommended
- **Dependencies**: databases, storage, network dependencies

### 1.3 Identify Stateful vs. Stateless Workloads

| Type | Characteristics | Migration Strategy |
|------|----------------|-------------------|
| **Stateless** | No local data persistence, horizontally scalable | Lift-and-shift or refactor-minimal |
| **Stateful** | Local databases, file storage, persistent data | Requires PersistentVolumes or managed DB migration |

**Healthcare Example**:
- ✅ Stateless: ML inference APIs, web frontends
- ⚠️ Stateful: Healthcare record databases, imaging storage

---

## Phase 2: Containerization

### 2.1 Create Dockerfile

For a Python-based healthcare analytics application:

```dockerfile
# Multi-stage build for security and size optimization
FROM python:3.11-slim as builder

WORKDIR /app

# Install dependencies in a virtual environment
COPY requirements.txt .
RUN python -m venv /opt/venv && \
    . /opt/venv/bin/activate && \
    pip install --no-cache-dir -r requirements.txt

# Runtime stage
FROM python:3.11-slim

# Create non-root user (HIPAA security requirement)
RUN useradd -m -u 1000 appuser && \
    apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
COPY --chown=appuser:appuser . .

# Switch to non-root user
USER appuser

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8080/health || exit 1

EXPOSE 8080

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "4", "app:app"]
```

### 2.2 Build and Test Container Locally

```bash
# Build image
docker build -t healthcare-app:v1.0.0 .

# Test locally
docker run -p 8080:8080 \
  -e DATABASE_URL=postgresql://localhost/healthcaredb \
  healthcare-app:v1.0.0

# Verify health endpoint
curl http://localhost:8080/health
```

### 2.3 Security Scan

```bash
# Scan for vulnerabilities (CRITICAL for healthcare compliance)
trivy image healthcare-app:v1.0.0 --severity HIGH,CRITICAL

# Expected output: No HIGH or CRITICAL vulnerabilities
```

### 2.4 Push to Container Registry

```bash
# AWS ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker tag healthcare-app:v1.0.0 \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com/healthcare-app:v1.0.0

docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/healthcare-app:v1.0.0

# Azure ACR
az acr login --name <registry-name>
docker tag healthcare-app:v1.0.0 <registry-name>.azurecr.io/healthcare-app:v1.0.0
docker push <registry-name>.azurecr.io/healthcare-app:v1.0.0
```

---

## Phase 3: Kubernetes Deployment

### 3.1 Externalize Configuration

Create ConfigMap for application settings:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: healthcare-app-config
  namespace: ml-workloads
data:
  LOG_LEVEL: "INFO"
  ENABLE_METRICS: "true"
  DATABASE_HOST: "postgres-service.database.svc.cluster.local"
```

Create Secret for sensitive data (encrypted at rest):

```bash
kubectl create secret generic healthcare-app-secrets \
  --from-literal=DATABASE_PASSWORD=<strong-password> \
  --from-literal=API_KEY=<api-key> \
  --namespace ml-workloads
```

### 3.2 Create Deployment Manifest

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: healthcare-app
  namespace: ml-workloads
  labels:
    app: healthcare-app
    compliance: hipaa
spec:
  replicas: 3
  selector:
    matchLabels:
      app: healthcare-app
  template:
    metadata:
      labels:
        app: healthcare-app
    spec:
      serviceAccountName: healthcare-app-sa
      
      # Security context (HIPAA requirement)
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        fsGroup: 1000
        seccompProfile:
          type: RuntimeDefault
      
      containers:
      - name: app
        image: <registry>/healthcare-app:v1.0.0
        imagePullPolicy: Always
        
        ports:
        - name: http
          containerPort: 8080
        
        # Resource limits (prevents resource exhaustion)
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "1"
        
        # Environment variables from ConfigMap
        envFrom:
        - configMapRef:
            name: healthcare-app-config
        
        # Secrets as environment variables
        env:
        - name: DATABASE_PASSWORD
          valueFrom:
            secretKeyRef:
              name: healthcare-app-secrets
              key: DATABASE_PASSWORD
        
        # Health checks
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 30
          periodSeconds: 10
        
        readinessProbe:
          httpGet:
            path: /ready
            port: 8080
          initialDelaySeconds: 10
          periodSeconds: 5
        
        # Security context for container
        securityContext:
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: true
          capabilities:
            drop:
            - ALL
        
        # Volume mounts for writable directories
        volumeMounts:
        - name: tmp
          mountPath: /tmp
      
      volumes:
      - name: tmp
        emptyDir: {}
```

### 3.3 Deploy to Kubernetes

```bash
# Apply namespace, RBAC, and deployment
kubectl apply -f kubernetes/security/network-policies.yaml
kubectl apply -f kubernetes/ai-ml-workloads/healthcare-app/

# Verify deployment
kubectl get pods -n ml-workloads
kubectl get svc -n ml-workloads

# Check logs
kubectl logs -n ml-workloads -l app=healthcare-app --tail=50
```

---

## Phase 4: Data Migration

### 4.1 For Stateful Applications

**Option A: Managed Database Migration**

```bash
# Example: Migrate from VM PostgreSQL to AWS RDS
pg_dump -h <vm-ip> -U postgres healthcaredb > backup.sql

# Restore to RDS
psql -h <rds-endpoint> -U admin healthcaredb < backup.sql

# Update application to use RDS endpoint
kubectl set env deployment/healthcare-app \
  -n ml-workloads \
  DATABASE_HOST=<rds-endpoint>
```

**Option B: Persistent Volumes in Kubernetes**

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: healthcare-data-pvc
  namespace: ml-workloads
spec:
  accessModes:
  - ReadWriteOnce
  storageClassName: encrypted-gp3  # HIPAA: encrypted storage
  resources:
    requests:
      storage: 100Gi
```

---

## Phase 5: Network Configuration

### 5.1 Create Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: healthcare-app
  namespace: ml-workloads
spec:
  type: ClusterIP
  selector:
    app: healthcare-app
  ports:
  - name: http
    port: 80
    targetPort: 8080
```

### 5.2 Configure Ingress (Optional)

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: healthcare-app-ingress
  namespace: ml-workloads
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - healthcare.example.com
    secretName: healthcare-tls
  rules:
  - host: healthcare.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: healthcare-app
            port:
              number: 80
```

---

## Phase 6: Validation & Testing

### 6.1 Functional Testing

```bash
# Port forward to test
kubectl port-forward -n ml-workloads svc/healthcare-app 8080:80

# Test endpoints
curl http://localhost:8080/health
curl http://localhost:8080/api/patients
```

### 6.2 Performance Testing

```bash
# Load testing with Apache Bench
ab -n 10000 -c 100 http://localhost:8080/api/patients

# Monitor during load
kubectl top pods -n ml-workloads
```

### 6.3 Security Validation

```bash
# Check for compliance
kubectl get pods -n ml-workloads -o json | \
  jq '.items[].spec.securityContext'

# Verify network policies
kubectl get networkpolicy -n ml-workloads
```

---

## Phase 7: Cutover

### 7.1 Gradual Traffic Migration

Use blue/green or canary deployment:

```bash
# Deploy new version with label
kubectl apply -f healthcare-app-v2.yaml

# Gradually shift traffic (using service mesh or ingress weights)
# 10% -> 50% -> 100%
```

### 7.2 Monitor During Cutover

```bash
# Watch logs
kubectl logs -n ml-workloads -l app=healthcare-app -f

# Monitor Prometheus metrics
kubectl port-forward -n monitoring svc/prometheus 9090:9090
```

### 7.3 Decommission VM

**Only after 48 hours of stable operation:**

```bash
# Stop VM (don't delete yet)
aws ec2 stop-instances --instance-ids i-1234567890abcdef0

# Wait 7 days, then terminate
aws ec2 terminate-instances --instance-ids i-1234567890abcdef0
```

---

## Compliance Checklist

- [ ] All container images scanned for vulnerabilities
- [ ] Secrets stored in encrypted secret store (AWS Secrets Manager, Azure Key Vault)
- [ ] Data encrypted at rest (EBS encryption, encrypted storage class)
- [ ] Data encrypted in transit (TLS 1.2+ for all communications)
- [ ] Audit logging enabled (CloudTrail, Azure Activity Logs)
- [ ] Network policies restrict pod-to-pod traffic
- [ ] Non-root containers with read-only root filesystem
- [ ] Resource limits configured to prevent DoS
- [ ] HIPAA compliance audit trail maintained
- [ ] Disaster recovery plan tested (RTO: 4h, RPO: 1h)

---

## Troubleshooting

### Issue: Pod stuck in Pending state

```bash
kubectl describe pod <pod-name> -n ml-workloads
# Check: Insufficient resources, PVC binding issues
```

### Issue: CrashLoopBackOff

```bash
kubectl logs <pod-name> -n ml-workloads --previous
# Check: Application errors, missing secrets, health check failures
```

### Issue: Slow performance

```bash
kubectl top pods -n ml-workloads
# Check: Resource limits too restrictive, database connection pool exhaustion
```

---

**Migration Complete!** ✅

Your healthcare application is now running on Kubernetes with full compliance controls.
