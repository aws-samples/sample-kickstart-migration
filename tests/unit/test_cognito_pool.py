from aws_cdk import App, Stack
from aws_cdk import assertions
from constructs import Construct
from kickstart.cognito_pool import KickstartCognitoStack
import pytest

class TestCognitoPool:

    def test___init___creates_cognito_resources(self):
        """
        Test that the __init__ method of KickstartCognitoStack creates the expected Cognito resources.
        This test verifies that a UserPool, UserPoolClient, and UserPoolGroups are created with the correct properties.
        """
        # Arrange
        app = App()
        stack = Stack(app, "TestStack")
        stage = "test"

        # Act
        cognito_stack = KickstartCognitoStack(stack, "TestCognitoStack", stage)

        # Assert
        template = assertions.Template.from_stack(cognito_stack)

        # Verify UserPool creation
        template.has_resource_properties("AWS::Cognito::UserPool", {
            "UserPoolName": "kickstart-user-pool"
        })

        # Verify UserPoolClient creation
        template.has_resource_properties("AWS::Cognito::UserPoolClient", {
            "UserPoolId": {"Ref": assertions.Match.any_value()},
            "ClientName": "kickstart-application-client"
        })

        # Verify UserPoolGroups creation
        template.resource_count_is("AWS::Cognito::UserPoolGroup", 3)
        template.has_resource_properties("AWS::Cognito::UserPoolGroup", {
            "GroupName": "migration-application-owner",
            "Description": "Group for application owners"
        })
        template.has_resource_properties("AWS::Cognito::UserPoolGroup", {
            "GroupName": "migration-execution-engineer",
            "Description": "Group for migration execution engineer"
        })
        template.has_resource_properties("AWS::Cognito::UserPoolGroup", {
            "GroupName": "migration-planner",
            "Description": "Group for planning team"
        })

        # Verify Outputs
        template.has_output("UserPoolId", {})
        template.has_output("UserPoolClientId", {})

    def test___init___missing_stage(self):
        """
        Test the __init__ method of KickstartCognitoStack when the 'stage' parameter is not provided.
        This test verifies that the method raises a TypeError when the required 'stage' argument is missing.
        """
        app = App()
        with pytest.raises(TypeError):
            KickstartCognitoStack(app, "TestStack")
