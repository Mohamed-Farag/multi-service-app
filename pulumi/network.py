import pulumi
import pulumi_aws as aws

class Network:
    def __init__(self, provider):
        self.provider = provider

        # 1. VPC
        self.vpc = aws.ec2.Vpc("multi-service-vpc",
            cidr_block="10.0.0.0/16",
            enable_dns_hostnames=True,
            enable_dns_support=True,
            tags={"Name": "multi-service-vpc"},
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # 2. Internet Gateway
        self.igw = aws.ec2.InternetGateway("multi-service-igw",
            vpc_id=self.vpc.id,
            tags={"Name": "multi-service-igw"},
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # 3. Subnets (Public)
        self.public_subnets = []
        available_azs = aws.get_availability_zones(
            state="available",
            opts=pulumi.InvokeOptions(provider=self.provider)
        )
        
        for i in range(2):
            subnet = aws.ec2.Subnet(f"public-subnet-{i}",
                vpc_id=self.vpc.id,
                cidr_block=f"10.0.{i}.0/24",
                availability_zone=available_azs.names[i],
                map_public_ip_on_launch=True,
                tags={"Name": f"multi-service-public-{i+1}"},
                opts=pulumi.ResourceOptions(provider=self.provider)
            )
            self.public_subnets.append(subnet)

        # 4. Route Table (Public)
        self.public_rt = aws.ec2.RouteTable("public-rt",
            vpc_id=self.vpc.id,
            routes=[aws.ec2.RouteTableRouteArgs(
                cidr_block="0.0.0.0/0",
                gateway_id=self.igw.id,
            )],
            tags={"Name": "multi-service-public-rt"},
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # Associate Route Table with Subnets
        for i, subnet in enumerate(self.public_subnets):
            aws.ec2.RouteTableAssociation(f"public-rt-assoc-{i}",
                subnet_id=subnet.id,
                route_table_id=self.public_rt.id,
                opts=pulumi.ResourceOptions(provider=self.provider)
            )

        # 5. Security Groups
        
        # ALB Security Group
        self.alb_sg = aws.ec2.SecurityGroup("alb-sg",
            vpc_id=self.vpc.id,
            description="Allow HTTP inbound traffic",
            ingress=[
                aws.ec2.SecurityGroupIngressArgs(
                    description="HTTP from anywhere",
                    from_port=80,
                    to_port=80,
                    protocol="tcp",
                    cidr_blocks=["0.0.0.0/0"],
                ),
                aws.ec2.SecurityGroupIngressArgs(
                    description="HTTP 8080 from anywhere",
                    from_port=8080,
                    to_port=8080,
                    protocol="tcp",
                    cidr_blocks=["0.0.0.0/0"],
                ),
            ],
            egress=[aws.ec2.SecurityGroupEgressArgs(
                from_port=0,
                to_port=0,
                protocol="-1",
                cidr_blocks=["0.0.0.0/0"],
            )],
            tags={"Name": "multi-service-alb-sg"},
            opts=pulumi.ResourceOptions(provider=self.provider)
        )

        # ECS Tasks Security Group
        self.ecs_tasks_sg = aws.ec2.SecurityGroup("ecs-tasks-sg",
            vpc_id=self.vpc.id,
            description="Allow inbound traffic from ALB",
            ingress=[
                aws.ec2.SecurityGroupIngressArgs(
                    description="HTTP from ALB",
                    from_port=0,
                    to_port=0,
                    protocol="-1",
                    security_groups=[self.alb_sg.id],
                ),
                aws.ec2.SecurityGroupIngressArgs(
                    description="Internal communication",
                    from_port=0,
                    to_port=0,
                    protocol="-1",
                    self=True,
                ),
            ],
            egress=[aws.ec2.SecurityGroupEgressArgs(
                from_port=0,
                to_port=0,
                protocol="-1",
                cidr_blocks=["0.0.0.0/0"],
            )],
            tags={"Name": "multi-service-ecs-tasks-sg"},
            opts=pulumi.ResourceOptions(provider=self.provider)
        )
