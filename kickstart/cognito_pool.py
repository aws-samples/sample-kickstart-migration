from aws_cdk import (
    Stack,
    aws_cognito as cognito
    
)
from constructs import Construct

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
        )