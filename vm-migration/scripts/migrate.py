#!/usr/bin/env python3
"""
VM Migration Script - Orchestrates migration from VMs to Kubernetes
Supports lift-and-shift, refactoring, and redesign strategies
"""

import yaml
import json
import subprocess
from pathlib import Path
from typing import Dict, List


class VMMigrator:
    """Orchestrates VM to Kubernetes migration"""
    
    def __init__(self, config_file: str):
        with open(config_file) as f:
            self.config = yaml.safe_load(f)
        
        self.vm_id = self.config['vm_id']
        self.strategy = self.config['migration_strategy']
        self.namespace = self.config.get('kubernetes_namespace', 'ml-workloads')
    
    def migrate(self):
        """Execute migration based on strategy"""
        print(f"🚀 Starting migration for VM: {self.vm_id}")
        print(f"   Strategy: {self.strategy}")
        
        if self.strategy == 'lift-and-shift':
            self._lift_and_shift()
        elif self.strategy == 'refactor-minimal':
            self._refactor_minimal()
        elif self.strategy == 'redesign-recommended':
            self._redesign()
        else:
            print(f"❌ Unknown strategy: {self.strategy}")
    
    def _lift_and_shift(self):
        """Simple containerization of existing VM"""
        print("\n📦 Executing Lift-and-Shift Migration")
        
        steps = [
            "1. Create VM snapshot",
            "2. Export application binaries and configs",
            "3. Build container image from snapshot",
            "4. Create Kubernetes Deployment manifest",
            "5. Deploy to cluster",
            "6. Validate functionality",
            "7. Update DNS/load balancer"
        ]
        
        for step in steps:
            print(f"   {step}")
        
        # Generate Kubernetes manifest
        manifest = self._generate_deployment_manifest()
        
        output_path = Path(f"kubernetes-manifests/{self.vm_id}-deployment.yaml")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            yaml.dump(manifest, f)
        
        print(f"\n✅ Manifest generated: {output_path}")
        print(f"   Run: kubectl apply -f {output_path}")
    
    def _refactor_minimal(self):
        """Refactor with minimal changes for cloud-native"""
        print("\n🔧 Executing Refactor-Minimal Migration")
        
        steps = [
            "1. Analyze application dependencies",
            "2. Externalize configuration to ConfigMaps/Secrets",
            "3. Update logging to stdout/stderr",
            "4. Create multi-stage Dockerfile",
            "5. Add health check endpoints",
            "6. Configure resource requests/limits",
            "7. Deploy with Horizontal Pod Autoscaler"
        ]
        
        for step in steps:
            print(f"   {step}")
        
        print("\n📝 Recommendations:")
        print("   - Move secrets to Kubernetes Secrets or AWS Secrets Manager")
        print("   - Configure external database (RDS/Azure SQL) instead of local DB")
        print("   - Use persistent volumes for stateful data")
    
    def _redesign(self):
        """Full redesign for cloud-native architecture"""
        print("\n🏗️  Executing Redesign Migration")
        
        print("   This VM requires significant architectural changes:")
        print("   - Decouple monolithic components into microservices")
        print("   - Implement service mesh (Istio) for traffic management")
        print("   - Use managed services (RDS, ElastiCache) instead of local services")
        print("   - Implement circuit breakers and retry logic")
        
        print("\n   Recommended approach:")
        print("   1. Keep VM running during phased migration")
        print("   2. Extract one service at a time to Kubernetes")
        print("   3. Use feature flags for gradual rollout")
        print("   4. Maintain dual-write during transition period")
    
    def _generate_deployment_manifest(self) -> Dict:
        """Generate Kubernetes Deployment manifest"""
        return {
            'apiVersion': 'apps/v1',
            'kind': 'Deployment',
            'metadata': {
                'name': f"migrated-{self.vm_id}",
                'namespace': self.namespace,
                'labels': {
                    'app': f"migrated-{self.vm_id}",
                    'migrated-from': 'vm'
                }
            },
            'spec': {
                'replicas': self.config.get('replicas', 2),
                'selector': {
                    'matchLabels': {
                        'app': f"migrated-{self.vm_id}"
                    }
                },
                'template': {
                    'metadata': {
                        'labels': {
                            'app': f"migrated-{self.vm_id}"
                        }
                    },
                    'spec': {
                        'containers': [{
                            'name': 'app',
                            'image': self.config.get('container_image', 'placeholder:latest'),
                            'ports': [{'containerPort': self.config.get('port', 8080)}],
                            'resources': {
                                'requests': {
                                    'memory': self.config.get('memory_request', '512Mi'),
                                    'cpu': self.config.get('cpu_request', '250m')
                                },
                                'limits': {
                                    'memory': self.config.get('memory_limit', '1Gi'),
                                    'cpu': self.config.get('cpu_limit', '1')
                                }
                            },
                            'livenessProbe': {
                                'httpGet': {
                                    'path': '/health',
                                    'port': self.config.get('port', 8080)
                                },
                                'initialDelaySeconds': 30,
                                'periodSeconds': 10
                            }
                        }]
                    }
                }
            }
        }


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Migrate VM to Kubernetes')
    parser.add_argument('--config', required=True, help='Migration config YAML file')
    
    args = parser.parse_args()
    
    migrator = VMMigrator(args.config)
    migrator.migrate()
