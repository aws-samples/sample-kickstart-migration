from aws_cdk import (
    Stack,
    CfnOutput,
    aws_cognito as cognito
    
)
from constructs import Construct
from cdk_nag import NagSuppressions

class KickstartCognitoStack(Stack):

    def __init__(
        self, 
        scope: Construct, 
        construct_id: str, 
        stage,
        **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        
        self.stage = stage

        userpool=cognito.UserPool(self, "kickstart-user-pool", 
            user_pool_name="kickstart-user-pool",
            sign_in_aliases=cognito.SignInAliases(email=True),
            self_sign_up_enabled=True,
            password_policy=cognito.PasswordPolicy(
                min_length=8,
                require_lowercase=True,
                require_uppercase=True,
                require_digits=True,
                require_symbols=True
            ),
            # Explicitly allow self-registration (not just admin-created users)
            user_invitation=cognito.UserInvitationConfig(
                email_subject="Welcome to KickStart Migration Tool",
                email_body="Hello {username}, you have been invited to join KickStart Migration Tool. Your temporary password is {####}"
            )
        )

        # Suppress Advanced Security Mode requirement due to cost considerations
        NagSuppressions.add_resource_suppressions(
            userpool,
            [
                {
                    "id": "AwsSolutions-COG3",
                    "reason": "Advanced Security Mode requires Cognito Plus plan which incurs additional costs. Standard security measures are sufficient for this application."
                }
            ]
        )

        # create a application client
        app_client=userpool.add_client("kickstart-application-client",
            user_pool_client_name="kickstart-application-client"
        )

        cognito.CfnUserPoolGroup(self, "kickstart-migration-application-owner",
            user_pool_id=userpool.user_pool_id,
            group_name="migration-application-owner",
            description="Group for application owners"
        )

        cognito.CfnUserPoolGroup(self, "kickstart-migration-execution-engineer",
            user_pool_id=userpool.user_pool_id,
            group_name="migration-execution-engineer",
            description="Group for migration execution engineer"
        )

        cognito.CfnUserPoolGroup(self, "kickstart-migration-planner",
            user_pool_id=userpool.user_pool_id,
            group_name="migration-planner",
            description="Group for planning team"
        )

        # Define outputs
        CfnOutput(self, "UserPoolId",
            value=userpool.user_pool_id,
            export_name="kickstart-user-pool-id"
        )
        
        CfnOutput(self, "UserPoolClientId",
            value=app_client.user_pool_client_id,
            export_name="kickstart-user-pool-client-id"
        )