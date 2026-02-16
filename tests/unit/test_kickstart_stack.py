import aws_cdk as cdk
from aws_cdk.assertions import Template, Match
import pytest
from kickstart.kickstart_stack import KickstartStack

@pytest.fixture
def template():
    app = cdk.App()
    stack = KickstartStack(app, "TestStack", stage="test")
    return Template.from_stack(stack)

def test_sqs_queue_created(template):
    template.has_resource_properties("AWS::SQS::Queue", {
        "VisibilityTimeout": 60
    })

def test_ssm_parameters_created(template):
    template.has_resource_properties("AWS::SSM::Parameter", {
        "Name": "/kickstart/wave-capacity",
        "Type": "String"
    })
    
    template.has_resource_properties("AWS::SSM::Parameter", {
        "Name": "/kickstart/wave-ingest-filter",
        "Type": "String"
    })

def test_dynamodb_tables_created(template):
    # Test apps table
    template.has_resource_properties("AWS::DynamoDB::GlobalTable", {
        "BillingMode": "PAY_PER_REQUEST",
        "KeySchema": [
            {"AttributeName": "appId", "KeyType": "HASH"}
        ]
    })
    
    # Test delegated users table
    template.has_resource_properties("AWS::DynamoDB::GlobalTable", {
        "BillingMode": "PAY_PER_REQUEST",
        "KeySchema": [
            {"AttributeName": "userEmail", "KeyType": "HASH"},
            {"AttributeName": "appId", "KeyType": "RANGE"}
        ]
    })

def test_lambda_functions_created(template):
    # Test ingest app data lambda
    template.has_resource_properties("AWS::Lambda::Function", {
        "Handler": "main.handler",
        "Runtime": "python3.13",
        "Timeout": 60
    })

def test_api_gateway_created(template):
    template.resource_count_is("AWS::ApiGateway::RestApi", 1)
    
    # Test API endpoints - most endpoints now use Cognito authorization
    template.has_resource_properties("AWS::ApiGateway::Method", {
        "HttpMethod": "OPTIONS",
        "AuthorizationType": "NONE"
    })

def test_cloudfront_distribution_created(template):
    template.has_resource_properties("AWS::CloudFront::Distribution", {
        "DistributionConfig": {
            "DefaultRootObject": "index.html",
            "Enabled": True,
            "Logging": {
                "IncludeCookies": True
            }
        }
    })

def test_s3_buckets_created(template):
    # Test website bucket
    template.has_resource_properties("AWS::S3::Bucket", {
        "PublicAccessBlockConfiguration": {
            "BlockPublicAcls": True,
            "BlockPublicPolicy": True,
            "IgnorePublicAcls": True,
            "RestrictPublicBuckets": True
        }
    })

def test_iam_roles_created(template):
    template.has_resource_properties("AWS::IAM::Role", {
        "AssumeRolePolicyDocument": {
            "Statement": [{
                "Action": "sts:AssumeRole",
                "Effect": "Allow",
                "Principal": {
                    "Service": "lambda.amazonaws.com"
                }
            }]
        }
    })

def test_event_rules_created(template):
    template.has_resource_properties("AWS::Events::Rule", {
        "ScheduleExpression": "cron(0 5 * * ? *)"
    })

def test_resource_counts(template):
    template.resource_count_is("AWS::Lambda::Function", 13)  # Verify total number of Lambda functions
    template.resource_count_is("AWS::DynamoDB::GlobalTable", 2)   # Verify number of DynamoDB tables
    template.resource_count_is("AWS::S3::Bucket", 6)        # Verify number of S3 buckets (includes logging buckets)


def test_init_with_invalid_stage(template):
    """
    Test the __init__ method with an invalid stage value.
    This test verifies that the KickstartStack constructor raises a ValueError
    when an invalid stage is provided.
    """
    app = cdk.App()
    with pytest.raises(ValueError):
        KickstartStack(app, "TestStack", stage="invalid_stage")
