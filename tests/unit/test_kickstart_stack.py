import aws_cdk as core
import aws_cdk.assertions as assertions

from kickstart.kickstart_stack import KickstartStack

# example tests. To run these tests, uncomment this file along with the example
# resource in kickstart/kickstart_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = KickstartStack(app, "kickstart")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
