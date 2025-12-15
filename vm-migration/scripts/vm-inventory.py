#!/usr/bin/env python3
"""
VM Inventory Script for Healthcare DevOps Platform
Discovers and catalogs VMs across cloud providers for Kubernetes migration
"""

import json
import argparse
from typing import Dict, List
from datetime import datetime

try:
    import boto3
    from azure.identity import DefaultAzureCredential
    from azure.mgmt.compute import ComputeManagementClient
except ImportError:
    print("Warning: Cloud SDK libraries not installed. Run: pip install -r requirements.txt")


class VMInventory:
    """Discover and catalog VMs for migration to Kubernetes"""
    
    def __init__(self, cloud_provider: str, region: str):
        self.cloud_provider = cloud_provider.lower()
        self.region = region
        self.inventory = []
    
    def discover_aws_vms(self) -> List[Dict]:
        """Discover EC2 instances in AWS"""
        print(f"🔍 Scanning AWS region: {self.region}")
        
        ec2 = boto3.client('ec2', region_name=self.region)
        
        try:
            response = ec2.describe_instances()
            
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    vm_info = {
                        'provider': 'aws',
                        'id': instance['InstanceId'],
                        'name': self._get_tag_value(instance.get('Tags', []), 'Name'),
                        'state': instance['State']['Name'],
                        'instance_type': instance['InstanceType'],
                        'private_ip': instance.get('PrivateIpAddress'),
                        'public_ip': instance.get('PublicIpAddress'),
                        'vpc_id': instance.get('VpcId'),
                        'subnet_id': instance.get('SubnetId'),
                        'security_groups': [sg['GroupId'] for sg in instance.get('SecurityGroups', [])],
                        'launch_time': str(instance['LaunchTime']),
                        'tags': {tag['Key']: tag['Value'] for tag in instance.get('Tags', [])},
                        'platform': instance.get('Platform', 'linux'),
                        'architecture': instance.get('Architecture'),
                        'discovered_at': datetime.now().isoformat()
                    }
                    
                    # Analyze migration complexity
                    vm_info['migration_assessment'] = self._assess_migration_complexity(vm_info)
                    
                    self.inventory.append(vm_info)
            
            print(f"✅ Found {len(self.inventory)} EC2 instances")
            return self.inventory
            
        except Exception as e:
            print(f"❌ Error discovering AWS VMs: {e}")
            return []
    
    def discover_azure_vms(self, subscription_id: str) -> List[Dict]:
        """Discover Virtual Machines in Azure"""
        print(f"🔍 Scanning Azure subscription: {subscription_id}")
        
        try:
            credential = DefaultAzureCredential()
            compute_client = ComputeManagementClient(credential, subscription_id)
            
            vms = compute_client.virtual_machines.list_all()
            
            for vm in vms:
                vm_info = {
                    'provider': 'azure',
                    'id': vm.id,
                    'name': vm.name,
                    'location': vm.location,
                    'vm_size': vm.hardware_profile.vm_size,
                    'resource_group': vm.id.split('/')[4],
                    'os_type': vm.storage_profile.os_disk.os_type,
                    'tags': vm.tags or {},
                    'discovered_at': datetime.now().isoformat()
                }
                
                vm_info['migration_assessment'] = self._assess_migration_complexity(vm_info)
                self.inventory.append(vm_info)
            
            print(f"✅ Found {len(self.inventory)} Azure VMs")
            return self.inventory
            
        except Exception as e:
            print(f"❌ Error discovering Azure VMs: {e}")
            return []
    
    def _assess_migration_complexity(self, vm_info: Dict) -> Dict:
        """Assess migration complexity for a VM"""
        complexity = {
            'score': 0,  # 0-10 scale
            'factors': [],
            'recommended_strategy': ''
        }
        
        # Check instance size
        if 'instance_type' in vm_info:
            if any(x in vm_info['instance_type'] for x in ['xlarge', '2xlarge']):
                complexity['score'] += 2
                complexity['factors'].append('Large instance - may need resource limits')
        
        # Check for Windows (more complex migration)
        if vm_info.get('platform') == 'windows' or vm_info.get('os_type') == 'Windows':
            complexity['score'] += 3
            complexity['factors'].append('Windows OS - requires base image selection')
        
        # Stateful workload indicators
        tags = vm_info.get('tags', {})
        if any(db in str(tags).lower() for db in ['database', 'db', 'postgres', 'mysql']):
            complexity['score'] += 4
            complexity['factors'].append('Database workload - requires StatefulSet + PVC')
        
        # Determine strategy
        if complexity['score'] <= 3:
            complexity['recommended_strategy'] = 'lift-and-shift'
        elif complexity['score'] <= 6:
            complexity['recommended_strategy'] = 'refactor-minimal'
        else:
            complexity['recommended_strategy'] = 'redesign-recommended'
        
        return complexity
    
    def _get_tag_value(self, tags: List[Dict], key: str) -> str:
        """Extract tag value from AWS tag list"""
        for tag in tags:
            if tag['Key'] == key:
                return tag['Value']
        return ''
    
    def export_to_json(self, output_file: str):
        """Export inventory to JSON file"""
        with open(output_file, 'w') as f:
            json.dump({
                'discovered_at': datetime.now().isoformat(),
                'total_vms': len(self.inventory),
                'cloud_provider': self.cloud_provider,
                'region': self.region,
                'vms': self.inventory
            }, f, indent=2)
        
        print(f"📄 Inventory exported to: {output_file}")
    
    def print_summary(self):
        """Print inventory summary"""
        print("\n" + "="*60)
        print("VM INVENTORY SUMMARY")
        print("="*60)
        print(f"Total VMs found: {len(self.inventory)}")
        
        # Group by migration complexity
        complexities = {}
        for vm in self.inventory:
            strategy = vm['migration_assessment']['recommended_strategy']
            complexities[strategy] = complexities.get(strategy, 0) + 1
        
        print("\nMigration Complexity Breakdown:")
        for strategy, count in complexities.items():
            print(f"  {strategy}: {count} VMs")
        
        print("\nTop 5 VMs by migration complexity:")
        sorted_vms = sorted(self.inventory, 
                          key=lambda x: x['migration_assessment']['score'], 
                          reverse=True)[:5]
        
        for vm in sorted_vms:
            print(f"\n  VM: {vm.get('name', vm['id'])}")
            print(f"    Complexity Score: {vm['migration_assessment']['score']}/10")
            print(f"    Strategy: {vm['migration_assessment']['recommended_strategy']}")
            print(f"    Factors: {', '.join(vm['migration_assessment']['factors'])}")


def main():
    parser = argparse.ArgumentParser(
        description='Discover and catalog VMs for Kubernetes migration'
    )
    parser.add_argument('--cloud', required=True, 
                       choices=['aws', 'azure', 'gcp'],
                       help='Cloud provider')
    parser.add_argument('--region', required=True,
                       help='Cloud region to scan')
    parser.add_argument('--subscription-id', 
                       help='Azure subscription ID (required for Azure)')
    parser.add_argument('--output', default='vm-inventory.json',
                       help='Output JSON file')
    
    args = parser.parse_args()
    
    print(f"🚀 Starting VM discovery for {args.cloud.upper()}")
    
    inventory = VMInventory(args.cloud, args.region)
    
    if args.cloud == 'aws':
        inventory.discover_aws_vms()
    elif args.cloud == 'azure':
        if not args.subscription_id:
            print("❌ --subscription-id required for Azure")
            return
        inventory.discover_azure_vms(args.subscription_id)
    else:
        print(f"❌ {args.cloud} not yet implemented")
        return
    
    inventory.print_summary()
    inventory.export_to_json(args.output)


if __name__ == '__main__':
    main()
