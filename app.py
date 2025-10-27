#!/usr/bin/env python3
import aws_cdk as cdk
from cdk_nag import AwsSolutionsChecks, NagSuppressions
from kickstart.cognito_pool import KickstartCognitoStack
from kickstart.kickstart_stack import KickstartStack

AWS_REGION = {"region": "us-east-1"} #Change region as per the required region
stage = 'dev'   #Change stage as per the required stage
app = cdk.App()

devContext = app.node.try_get_context('dev')

cognitoStack = KickstartCognitoStack(
    app, f"MIGRATION-KICKSTART-COGNITO-{stage}", stage, 
    env={ "account": devContext["account"], "region": devContext["region"] }
)

kickstartStack = KickstartStack(
    app, f"MIGRATION-KICKSTART-APP-{stage}", stage, 
    env={ "account": devContext["account"], "region": devContext["region"] }
)
kickstartStack.add_dependency(cognitoStack)

# Add CDK-NAG suppression for BucketNotificationsHandler AWS managed policy
NagSuppressions.add_stack_suppressions(
    kickstartStack,
    [
        {
            "id": "AwsSolutions-IAM4",
            "reason": "BucketNotificationsHandler uses AWS managed policy for Lambda basic execution role which is acceptable for S3 event notifications",
            "appliesTo": ["Policy::arn:<AWS::Partition>:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"]
        }
    ]
)

# Add suppression for Lambda CloudWatch logs wildcard permissions
NagSuppressions.add_resource_suppressions(
    kickstartStack.node.find_child("get_apps_role").node.find_child("DefaultPolicy"),
    [
        {
            "id": "AwsSolutions-IAM5",
            "reason": "Wildcard permission required for Lambda CloudWatch logs as log stream names are dynamically generated",
            "appliesTo": ["Resource::arn:aws:logs:<AWS::Region>:<AWS::AccountId>:log-group:/aws/lambda/get_apps*"]
        },
        {
            "id": "AwsSolutions-IAM5",
            "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
            "appliesTo": ["Resource::<appstabledev25D0295E.Arn>/index/*"]
        }
    ]
)




cdk.Aspects.of(app).add(AwsSolutionsChecks(verbose=True))

app.synth()
