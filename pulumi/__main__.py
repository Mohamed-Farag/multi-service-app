import os
from dotenv import load_dotenv

# Load environment variables from .env file first
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

import pulumi
import pulumi_aws as aws
from network import Network
from iam import Iam
from alb import Alb
from ecs import Ecs

# Configure AWS Provider explicitly using environment variables
# This ensures that Pulumi uses the credentials from our .env file
aws_region = os.environ.get('AWS_REGION', 'us-east-1')
aws_provider = aws.Provider("aws-provider",
    region=aws_region,
    access_key=os.environ.get('AWS_ACCESS_KEY_ID'),
    secret_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
    token=os.environ.get('AWS_SESSION_TOKEN') # Optional, for temporary credentials
)


# 1. Network Stack (VPC, Subnets, Security Groups)
network = Network(provider=aws_provider)

# 2. IAM Stack (Roles)
iam = Iam(provider=aws_provider)

# 3. ALB Stack (Load Balancer, Listener, Target Groups)
alb = Alb(
    provider=aws_provider,
    vpc_id=network.vpc.id,
    subnet_ids=[s.id for s in network.public_subnets],
    security_group_ids=[network.alb_sg.id]
)

# 4. ECS Stack (Cluster, Services)
ecs = Ecs(
    provider=aws_provider,
    vpc_id=network.vpc.id,
    subnet_ids=[s.id for s in network.public_subnets],
    security_group_ids=[network.ecs_tasks_sg.id],
    target_groups={
        'a': alb.tg_a,
        'b': alb.tg_b,
    },
    roles={
        'execution': iam.ecs_execution_role,
        'task': iam.ecs_task_role
    }
)

# Output the ALB URL
pulumi.export("alb_url", alb.alb.dns_name)
