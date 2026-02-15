import unittest
import pulumi

class MyMocks(pulumi.runtime.Mocks):
    def new_resource(self, args: pulumi.runtime.MockResourceArgs):
        outputs = args.inputs
        return [args.name + '_id', outputs]

    def call(self, args: pulumi.runtime.MockCallArgs):
        return {}

pulumi.runtime.set_mocks(
    MyMocks(),
    preview=False,  # Sets the flag for "dry run" vs "actual run"
    project="multi-service-app",
    stack="test"
)

# Import the code to test AFTER setting mocks
# This is crucial because Pulumi code runs on import
from network import Network
from alb import Alb

class TestInfrastructure(unittest.TestCase):
    @pulumi.runtime.test
    def test_alb_is_internet_facing(self):
        # Create networking (mocks will handle the calls)
        network = Network()
        alb = Alb(
            vpc_id=network.vpc.id,
            subnet_ids=[s.id for s in network.public_subnets],
            security_group_ids=[network.alb_sg.id]
        )

        def check_internal(internal):
            self.assertFalse(internal, "ALB must be internet-facing (internal=False)")

        return alb.alb.internal.apply(check_internal)

    @pulumi.runtime.test
    def test_sg_ingress_rules(self):
        network = Network()
        
        def check_ingress(ingress):
            # Example check: Ensure we are not opening Port 22 (SSH) to the world
            for rule in ingress:
                if rule.get('from_port') == 22 and "0.0.0.0/0" in rule.get('cidr_blocks', []):
                    self.fail("Security Group opens Port 22 to the world!")

        return network.alb_sg.ingress.apply(check_ingress)
