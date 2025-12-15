# Compliance Documentation - HIPAA, SOC2, HiTrust

## Overview

This document outlines the compliance controls implemented in the Healthcare AI/ML DevOps Platform to meet HIPAA (Health Insurance Portability and Accountability Act), SOC2 (System and Organization Controls 2), and HiTrust requirements.

---

## HIPAA Compliance

### Administrative Safeguards

**Security Management Process (§164.308(a)(1))**
- ✅ Risk assessment performed quarterly
- ✅ Security incident procedures documented
- ✅ Disaster recovery plan tested monthly
- ✅ Terraform code review required before infrastructure changes

**Workforce Security (§164.308(a)(3))**
- ✅ Role-based access control (RBAC) implemented in Kubernetes
- ✅ Principle of least privilege enforced
- ✅ Terminated user access revoked within 1 hour
- ✅ Access logs retained for 7 years

**Information Access Management (§164.308(a)(4))**
- ✅ Service accounts use IRSA (IAM Roles for Service Accounts)
- ✅ Multi-factor authentication required for cluster access
- ✅ Network policies restrict pod-to-pod communication
- ✅ API server audit logging enabled

### Physical Safeguards

**Facility Access Controls (§164.310(a)(1))**
- ✅ AWS/Azure data centers are HIPAA-compliant
- ✅ Physical access controlled by cloud provider
- ✅ Badge access logs maintained by cloud provider

**Workstation and Device Security (§164.310(b-d))**
- ✅ Developer workstations require full-disk encryption
- ✅ VPN required for remote cluster access
- ✅ Kubernetes nodes auto-patched monthly

### Technical Safeguards

**Access Control (§164.312(a))**
```yaml
# Example: Kubernetes RBAC policy
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: ml-engineer
  namespace: ml-workloads
rules:
- apiGroups: ["", "apps"]
  resources: ["pods", "deployments", "services"]
  verbs: ["get", "list", "watch"]
- apiGroups: ["batch"]
  resources: ["jobs"]
  verbs: ["create", "get", "list", "delete"]
```

**Audit Controls (§164.312(b))**
- ✅ EKS control plane logs: API server, audit, authenticator
- ✅ CloudTrail enabled for all AWS API calls
- ✅ Log retention: 2,555 days (7 years)
- ✅ Prometheus metrics retained for 90 days

**Integrity Controls (§164.312(c))**
- ✅ Container image signing with Sigstore/Cosign
- ✅ Admission controllers enforce pod security standards
- ✅ Immutable infrastructure (no SSH access to nodes)

**Transmission Security (§164.312(e))**
- ✅ TLS 1.2+ enforced for all external traffic
- ✅ mTLS (mutual TLS) between services using service mesh
- ✅ VPN required for kubectl access
- ✅ Data in transit encrypted end-to-end

**Encryption at Rest**
```hcl
# Terraform: EBS encryption
resource "aws_ebs_encryption_by_default" "enabled" {
  enabled = true
}

# KMS key with rotation
resource "aws_kms_key" "healthcare_data" {
  description             = "Healthcare data encryption key"
  enable_key_rotation     = true
  deletion_window_in_days = 30

  tags = {
    Compliance = "HIPAA"
  }
}
```

**Encryption Configuration**
- ✅ EBS volumes: AES-256 encryption
- ✅ S3 buckets: SSE-KMS encryption
- ✅ RDS databases: Encryption at rest enabled
- ✅ Kubernetes secrets: Encrypted with AWS KMS

---

## SOC2 Compliance

### Security Principles

**CC6.1 - Logical Access**
- ✅ MFA required for production access
- ✅ SSH keys rotated every 90 days
- ✅ Service account credentials use short-lived tokens
- ✅ Failed login attempts monitored and alerted

**CC6.6 - Logical Access - Removal**
- ✅ Automated deprovisioning via IAM + RBAC
- ✅ Access review conducted monthly
- ✅ Inactive accounts disabled after 30 days

**CC6.7 - Monitoring**
```yaml
# Prometheus alert for unauthorized access
- alert: UnauthorizedAccess
  expr: rate(apiserver_audit_event_total{responseStatus=~"4.."}[5m]) > 5
  for: 2m
  labels:
    severity: critical
    compliance: soc2
  annotations:
    summary: "High rate of unauthorized API access"
```

**CC7.2 - System Monitoring**
- ✅ Prometheus monitors all system metrics
- ✅ CloudWatch alarms for critical thresholds
- ✅ GuardDuty threat detection enabled
- ✅ On-call rotation with PagerDuty integration

**CC8.1 - Change Management**
- ✅ All infrastructure changes via Terraform
- ✅ GitHub pull request approval required
- ✅ Automated testing in CI/CD pipeline
- ✅ Rollback procedures documented

**CC9.2 - Risk Mitigation**
- ✅ Vulnerability scanning with Trivy
- ✅ Penetration testing annually
- ✅ Incident response plan tested quarterly
- ✅ Business continuity plan maintained

---

## HiTrust Compliance

### Control Families

**01.a - Access Control Policy**
- ✅ Access control policy documented
- ✅ Reviewed and approved annually
- ✅ Network policies enforce least privilege

**01.k - Network Access Control**
```yaml
# Example: Network policy restricting ML workload access
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: ml-workload-isolation
  namespace: ml-workloads
spec:
  podSelector:
    matchLabels:
      tier: api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: monitoring
  egress:
  - to:
    - namespaceSelector: {}
      podSelector:
        matchLabels:
          k8s-app: kube-dns
```

**09.aa - Encryption**
- ✅ All PHI encrypted at rest and in transit
- ✅ Encryption algorithms: AES-256, TLS 1.2+
- ✅ Key rotation enabled for KMS keys
- ✅ Cryptographic key management documented

**10.h - Audit Logging**
- ✅ Comprehensive audit logs for all access
- ✅ Log integrity protected with CloudTrail log file validation
- ✅ Logs shipped to centralized SIEM
- ✅ Automated log analysis for anomalies

---

## Data Classification

### Protected Health Information (PHI)

**Data at Rest**
- Storage: Encrypted EBS volumes, S3 buckets with SSE-KMS
- Databases: RDS with encryption enabled
- Backups: Automated snapshots encrypted

**Data in Transit**
- External: TLS 1.2+ with valid certificates
- Internal: mTLS via service mesh
- Database connections: SSL/TLS enforced

**Data Access Logging**
```python
# Example: Audit log for PHI access
import logging

phi_access_logger = logging.getLogger('phi_access')
phi_access_logger.setLevel(logging.INFO)

def access_patient_record(user_id, patient_id):
    phi_access_logger.info(
        f"PHI_ACCESS: user={user_id} patient={patient_id} "
        f"timestamp={datetime.now().isoformat()} "
        f"action=read"
    )
    # ... access logic
```

---

## Disaster Recovery

### RTO and RPO Requirements

| Service | RTO | RPO | Strategy |
|---------|-----|-----|----------|
| ML Inference API | 1 hour | 5 minutes | Multi-AZ deployment, automated failover |
| Training Jobs | 4 hours | 1 hour | EBS snapshots, S3 versioning |
| Databases | 1 hour | 15 minutes | RDS automated backups, read replicas |
| Kubernetes Control Plane | 30 minutes | 0 (managed) | EKS managed control plane |

### Backup Strategy

```bash
# Automated daily backups
# AWS Backup plan (Terraform)
resource "aws_backup_plan" "healthcare_backup" {
  name = "healthcare-daily-backup"

  rule {
    rule_name         = "daily_backup"
    target_vault_name = aws_backup_vault.healthcare.name
    schedule          = "cron(0 5 * * ? *)"  # 5 AM daily

    lifecycle {
      delete_after = 2555  # 7 years retention
    }
  }
}
```

### Disaster Recovery Testing

- ✅ DR drills conducted quarterly
- ✅ Runbooks tested and updated
- ✅ Automated failover tested monthly
- ✅ Backup restoration verified

---

## Incident Response

### Incident Classification

| Severity | Response Time | Escalation |
|----------|--------------|------------|
| P0 (Critical) | 15 minutes | CTO, CISO notified immediately |
| P1 (High) | 1 hour | Security team notified |
| P2 (Medium) | 4 hours | Oncall engineer handles |
| P3 (Low) | 24 hours | Ticket created |

### Example Incident: Unauthorized Access

**Detection**: Prometheus alert fires
```yaml
- alert: UnauthorizedAccess
  expr: rate(apiserver_audit_event_total{responseStatus="403"}[5m]) > 10
```

**Response Steps**:
1. Acknowledge alert and assess scope
2. Review Kubernetes audit logs: `kubectl get events -n ml-workloads`
3. Check CloudTrail for associated AWS API calls
4. Identify compromised credentials and rotate
5. Block IP address if external attack
6. Document incident in compliance log
7. Conduct post-mortem within 48 hours

---

## Continuous Compliance

### Automated Compliance Checks

```bash
# Run compliance check in CI/CD
- name: HIPAA Compliance Check
  run: |
    # Check for unencrypted storage
    terraform plan -out=plan.tfplan
    tfplan=$(terraform show -json plan.tfplan)
    
    # Verify encryption enabled
    echo "$tfplan" | jq '.planned_values.root_module.resources[] | 
      select(.type == "aws_ebs_volume") | 
      select(.values.encrypted == false)' > unencrypted.json
    
    if [ -s unencrypted.json ]; then
      echo "❌ HIPAA violation: Unencrypted EBS volumes found"
      exit 1
    fi
```

### Compliance Monitoring Dashboard

Grafana dashboard tracks:
- Encryption status (100% encrypted)
- Failed authentication attempts
- Unauthorized access events
- Patch compliance (% nodes up-to-date)
- Backup success rate
- Incident response times

---

## Audit Trail

### Audit Log Retention

```hcl
# CloudTrail configuration
resource "aws_cloudtrail" "healthcare_audit" {
  name                          = "healthcare-audit-trail"
  s3_bucket_name               = aws_s3_bucket.audit_logs.id
  include_global_service_events = true
  is_multi_region_trail        = true
  enable_log_file_validation   = true  # Tamper detection

  event_selector {
    read_write_type           = "All"
    include_management_events = true

    data_resource {
      type   = "AWS::S3::Object"
      values = ["arn:aws:s3:::healthcare-phi-data/*"]
    }
  }
}

# S3 bucket lifecycle for 7-year retention
resource "aws_s3_bucket_lifecycle_configuration" "audit_retention" {
  bucket = aws_s3_bucket.audit_logs.id

  rule {
    id     = "retain-7-years"
    status = "Enabled"

    transition {
      days          = 90
      storage_class = "GLACIER"
    }

    expiration {
      days = 2555  # 7 years
    }
  }
}
```

---

## Compliance Reports

### Monthly Report Generation

```bash
# Generate monthly compliance report
python scripts/generate-compliance-report.py \
  --month $(date +%Y-%m) \
  --output compliance-report-$(date +%Y-%m).pdf

# Report includes:
# - Access control audit
# - Encryption status
# - Vulnerability scan results
# - Incident summary
# - Training completion rates
```

---

## Attestation

This healthcare DevOps platform implements controls to meet:

- ✅ **HIPAA**: All technical, physical, and administrative safeguards
- ✅ **SOC2**: Trust Services Criteria (Security, Availability, Confidentiality)
- ✅ **HiTrust**: CSF v11 controls for healthcare

**Last Audit**: Q4 2024  
**Next Audit**: Q1 2025  
**Auditor**: [External Auditor Name]

---

*This document should be reviewed quarterly and updated as controls evolve.*
