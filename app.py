#!/usr/bin/env python3
import aws_cdk as cdk
from kickstart.cognito_pool import KickstartCognitoStack
from kickstart.kickstart_stack import KickstartStack

AWS_REGION = {"region": "us-east-1"} #Change region as per the required region
stage = 'dev'   #Change stage as per the required stage
app = cdk.App()

devContext = app.node.try_get_context('dev')

print(devContext)
cognitoStack = KickstartCognitoStack(
    app, f"MIGRATION-KICKSTART-COGNITO-{stage}", stage, 
    env={ "account": devContext["account"], "region": devContext["region"] }
)

KickstartStack(
    app, f"MIGRATION-KICKSTART-APP-{stage}", stage, 
    env={ "account": devContext["account"], "region": devContext["region"] }
).add_dependency(cognitoStack)

app.synth()
