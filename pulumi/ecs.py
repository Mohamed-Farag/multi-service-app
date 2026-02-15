import pulumi
import pulumi_aws as aws
import json

class Ecs:
    def __init__(self, provider, vpc_id, subnet_ids, security_group_ids, target_groups, roles):
        self.provider = provider

        # 1. ECS Cluster
        self.cluster = aws.ecs.Cluster("multi-service-cluster",
            name="multi-service-cluster",
            settings=[aws.ecs.ClusterSettingArgs(
                name="containerInsights",
                value="enabled",
            )],
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # 2. Service Discovery
        self.namespace = aws.servicediscovery.PrivateDnsNamespace("service-discovery",
            name="service.local",
            description="Service discovery namespace",
            vpc=vpc_id,
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # ----------------- SERVICE A -----------------
        
        # Task Definition
        self.task_def_a = aws.ecs.TaskDefinition("service-a",
            family="service-a",
            network_mode="awsvpc",
            requires_compatibilities=["FARGATE"],
            cpu="256",
            memory="512",
            execution_role_arn=roles['execution'].arn,
            task_role_arn=roles['task'].arn,
            container_definitions=json.dumps([{
                "name": "service-a",
                "image": "mohamedfarag96/service_a:latest",
                "essential": True,
                "portMappings": [{
                    "containerPort": 5000,
                    "hostPort": 5000
                }]
            }]),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # Service Discovery Service
        self.sd_service_a = aws.servicediscovery.Service("sd-service-a",
            name="service-a",
            dns_config=aws.servicediscovery.ServiceDnsConfigArgs(
                namespace_id=self.namespace.id,
                dns_records=[aws.servicediscovery.ServiceDnsConfigDnsRecordArgs(
                    ttl=10,
                    type="A",
                )],
                routing_policy="MULTIVALUE"
            ),
            health_check_custom_config=aws.servicediscovery.ServiceHealthCheckCustomConfigArgs(
                failure_threshold=1
            ),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # ECS Service
        self.service_a = aws.ecs.Service("service-a-svc",
            name="service-a",
            cluster=self.cluster.id,
            task_definition=self.task_def_a.arn,
            desired_count=1,
            launch_type="FARGATE",
            network_configuration=aws.ecs.ServiceNetworkConfigurationArgs(
                subnets=subnet_ids,
                security_groups=security_group_ids,
                assign_public_ip=True,
            ),
            load_balancers=[aws.ecs.ServiceLoadBalancerArgs(
                target_group_arn=target_groups['a'].arn,
                container_name="service-a",
                container_port=5000,
            )],
            service_registries=aws.ecs.ServiceServiceRegistriesArgs(
                registry_arn=self.sd_service_a.arn
            ),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # ----------------- SERVICE B -----------------

        # Task Definition
        self.task_def_b = aws.ecs.TaskDefinition("service-b",
            family="service-b",
            network_mode="awsvpc",
            requires_compatibilities=["FARGATE"],
            cpu="256",
            memory="512",
            execution_role_arn=roles['execution'].arn,
            task_role_arn=roles['task'].arn,
            container_definitions=json.dumps([{
                "name": "service-b",
                "image": "mohamedfarag96/service_b:latest",
                "essential": True,
                "portMappings": [{
                    "containerPort": 5001,
                    "hostPort": 5001
                }],
                "environment": [{
                    "name": "SERVICE_A_URL",
                    "value": "http://service-a.service.local:5000"
                }]
            }]),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # ECS Service
        self.service_b = aws.ecs.Service("service-b-svc",
            name="service-b",
            cluster=self.cluster.id,
            task_definition=self.task_def_b.arn,
            desired_count=1,
            launch_type="FARGATE",
            network_configuration=aws.ecs.ServiceNetworkConfigurationArgs(
                subnets=subnet_ids,
                security_groups=security_group_ids,
                assign_public_ip=True,
            ),
            load_balancers=[aws.ecs.ServiceLoadBalancerArgs(
                target_group_arn=target_groups['b'].arn,
                container_name="service-b",
                container_port=5001,
            )],
            opts=pulumi.ResourceOptions(provider=self.provider)
        )
