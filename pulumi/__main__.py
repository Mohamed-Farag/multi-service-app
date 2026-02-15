import pulumi
import pulumi_aws as aws
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

from network import Network
from iam import Iam
from alb import Alb
from ecs import Ecs

# 1. Network Stack (VPC, Subnets, Security Groups)
network = Network()

# 2. IAM Stack (Roles)
iam = Iam()

# 3. ALB Stack (Load Balancer, Listener, Target Groups)
alb = Alb(
    vpc_id=network.vpc.id,
    subnet_ids=[s.id for s in network.public_subnets],
    security_group_ids=[network.alb_sg.id]
)

# 4. ECS Stack (Cluster, Services)
ecs = Ecs(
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
