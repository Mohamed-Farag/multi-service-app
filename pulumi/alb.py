import pulumi
import pulumi_aws as aws

class Alb:
    def __init__(self, provider, vpc_id, subnet_ids, security_group_ids):
        self.provider = provider
        
        # 1. Application Load Balancer
        self.alb = aws.lb.LoadBalancer("multi-service-alb",
            name="multi-service-alb",
            internal=False,
            load_balancer_type="application",
            security_groups=security_group_ids,
            subnets=subnet_ids,
            tags={"Name": "multi-service-alb"},
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # 2. Target Group A (Port 5000)
        self.tg_a = aws.lb.TargetGroup("service-a-tg",
            name="service-a-tg",
            port=5000,
            protocol="HTTP",
            vpc_id=vpc_id,
            target_type="ip", # Required for Fargate
            health_check=aws.lb.TargetGroupHealthCheckArgs(
                path="/",
                healthy_threshold=2,
                unhealthy_threshold=10,
            ),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # Listener A (Port 80)
        self.listener_a = aws.lb.Listener("listener-a",
            load_balancer_arn=self.alb.arn,
            port=80,
            protocol="HTTP",
            default_actions=[aws.lb.ListenerDefaultActionArgs(
                type="forward",
                target_group_arn=self.tg_a.arn
            )],
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # 3. Target Group B (Port 5001)
        self.tg_b = aws.lb.TargetGroup("service-b-tg",
            name="service-b-tg",
            port=5001,
            protocol="HTTP",
            vpc_id=vpc_id,
            target_type="ip",
            health_check=aws.lb.TargetGroupHealthCheckArgs(
                path="/",
                healthy_threshold=2,
                unhealthy_threshold=10,
            ),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # Listener B (Port 8080)
        self.listener_b = aws.lb.Listener("listener-b",
            load_balancer_arn=self.alb.arn,
            port=8080,
            protocol="HTTP",
            default_actions=[aws.lb.ListenerDefaultActionArgs(
                type="forward",
                target_group_arn=self.tg_b.arn
            )],
            opts=pulumi.ResourceOptions(provider=self.provider)
        )
