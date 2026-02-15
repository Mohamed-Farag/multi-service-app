import pulumi
import pulumi_aws as aws
import json

class Iam:
    def __init__(self, provider):
        self.provider = provider

        # 1. ECS Execution Role
        # Used by the ECS agent/container runtime (e.g. to pull images, send logs)
        self.ecs_execution_role = aws.iam.Role("ecs_execution_role",
            name="multi-service-execution-role",
            assume_role_policy=json.dumps({
                "Version": "2012-10-17",
                "Statement": [{
                    "Action": "sts:AssumeRole",
                    "Principal": {"Service": "ecs-tasks.amazonaws.com"},
                    "Effect": "Allow"
                }]
            }),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        aws.iam.RolePolicyAttachment("ecs_execution_role_policy",
            role=self.ecs_execution_role.name,
            policy_arn="arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy",
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # 2. ECS Task Role
        # Used by the actual application code inside the container
        self.ecs_task_role = aws.iam.Role("ecs_task_role",
            name="multi-service-task-role",
            assume_role_policy=json.dumps({
                "Version": "2012-10-17",
                "Statement": [{
                    "Action": "sts:AssumeRole",
                    "Principal": {"Service": "ecs-tasks.amazonaws.com"},
                    "Effect": "Allow"
                }]
            }),
            opts=pulumi.ResourceOptions(provider=self.provider)
        )
