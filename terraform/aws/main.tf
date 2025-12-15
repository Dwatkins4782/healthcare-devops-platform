# AWS EKS Cluster for Healthcare AI/ML Platform
# Production-grade Kubernetes cluster with compliance controls

terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Uncomment for remote state (recommended for production)
  # backend "s3" {
  #   bucket         = "healthcare-terraform-state"
  #   key            = "eks/terraform.tfstate"
  #   region         = "us-east-1"
  #   encrypt        = true
  #   dynamodb_table = "terraform-state-lock"
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "Healthcare-AI-ML-Platform"
      Environment = var.environment
      ManagedBy   = "Terraform"
      Compliance  = "HIPAA-SOC2"
    }
  }
}

# VPC and Networking
module "vpc" {
  source = "../modules/networking"

  cluster_name = var.cluster_name
  environment  = var.environment
  vpc_cidr     = var.vpc_cidr
  
  private_subnet_cidrs = var.private_subnet_cidrs
  public_subnet_cidrs  = var.public_subnet_cidrs
  availability_zones   = var.availability_zones

  enable_flow_logs = true  # Required for compliance
  enable_nat_gateway = true
}

# EKS Cluster
module "eks" {
  source = "../modules/kubernetes-cluster"

  cluster_name    = var.cluster_name
  cluster_version = var.kubernetes_version
  environment     = var.environment

  vpc_id          = module.vpc.vpc_id
  private_subnets = module.vpc.private_subnet_ids

  # Node groups for different workload types
  node_groups = {
    general = {
      desired_size = 2
      min_size     = 2
      max_size     = 10
      instance_types = ["t3.large"]
      capacity_type  = "ON_DEMAND"
      labels = {
        workload = "general"
      }
    }
    
    ml_cpu = {
      desired_size = 1
      min_size     = 0
      max_size     = 5
      instance_types = ["c6i.2xlarge"]  # Compute optimized
      capacity_type  = "SPOT"
      labels = {
        workload = "ml-cpu"
      }
      taints = [{
        key    = "ml-workload"
        value  = "cpu"
        effect = "NoSchedule"
      }]
    }
    
    ml_gpu = {
      desired_size = 1
      min_size     = 0
      max_size     = 3
      instance_types = ["g5.xlarge"]  # GPU instances
      capacity_type  = "ON_DEMAND"
      labels = {
        workload = "ml-gpu"
      }
      taints = [{
        key    = "nvidia.com/gpu"
        value  = "true"
        effect = "NoSchedule"
      }]
    }
  }

  # Security and compliance
  enable_irsa                    = true
  enable_cluster_encryption      = true
  cluster_encryption_kms_key_arn = module.compliance.kms_key_arn
  
  cluster_endpoint_private_access = true
  cluster_endpoint_public_access  = var.environment == "dev" ? true : false
  
  cluster_enabled_log_types = [
    "api",
    "audit",
    "authenticator",
    "controllerManager",
    "scheduler"
  ]
}

# Compliance Controls (Encryption, Audit Logging)
module "compliance" {
  source = "../modules/compliance"

  cluster_name = var.cluster_name
  environment  = var.environment
  
  enable_kms_encryption = true
  kms_key_rotation      = true
  
  # CloudTrail for audit logging
  enable_cloudtrail     = true
  cloudtrail_s3_bucket  = "healthcare-audit-logs-${var.environment}"
  log_retention_days    = 2555  # 7 years for HIPAA compliance
  
  # GuardDuty for threat detection
  enable_guardduty = true
}

# Monitoring and Observability
module "monitoring" {
  source = "../modules/monitoring"

  cluster_name = var.cluster_name
  environment  = var.environment
  
  enable_container_insights = true
  enable_prometheus         = true
  
  # CloudWatch alarms
  alarms = {
    high_cpu = {
      metric_name         = "CPUUtilization"
      threshold           = 80
      evaluation_periods  = 2
      alarm_description   = "CPU utilization is too high"
    }
    high_memory = {
      metric_name         = "MemoryUtilization"
      threshold           = 85
      evaluation_periods  = 2
      alarm_description   = "Memory utilization is too high"
    }
  }
}

# Outputs
output "cluster_endpoint" {
  description = "EKS cluster endpoint"
  value       = module.eks.cluster_endpoint
  sensitive   = true
}

output "cluster_name" {
  description = "EKS cluster name"
  value       = module.eks.cluster_name
}

output "cluster_security_group_id" {
  description = "Security group ID for the cluster"
  value       = module.eks.cluster_security_group_id
}

output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "kms_key_id" {
  description = "KMS key ID for encryption"
  value       = module.compliance.kms_key_id
}

output "configure_kubectl" {
  description = "Command to configure kubectl"
  value       = "aws eks update-kubeconfig --name ${module.eks.cluster_name} --region ${var.aws_region}"
}
