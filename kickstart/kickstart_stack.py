from aws_cdk import (
    Stack, Aws, CfnOutput, Fn,
    aws_apigateway as apigw,
    aws_lambda as _lambda,
    aws_iam as iam,
    aws_s3 as s3,
    aws_dynamodb as dynamodb,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_ssm as ssm,
    aws_events as events,
    aws_events_targets as targets,
    aws_lambda_event_sources as eventsources,
    Duration,
    aws_kms as kms,
    aws_sqs as sqs,
    aws_logs as logs,
    aws_cognito as cognito
)
from constructs import Construct
from cdk_nag import NagSuppressions

class KickstartStack(Stack):

    def __init__(
        self, 
        scope: Construct, 
        construct_id: str, 
        stage,
        **kwargs) -> None:

        # Add validation for stage parameter
        valid_stages = ['dev', 'test', 'prod']  # define your valid stages
        if stage not in valid_stages:
            raise ValueError(f"Invalid stage '{stage}'. Stage must be one of {valid_stages}")

        super().__init__(scope, construct_id, **kwargs)
        self.stage = stage

        # Create DLQ first
        kickstart_dlq = sqs.Queue(
            self, "kickstart_dlq",
            visibility_timeout=Duration.seconds(60)
        )

        # Create SQS queue with policy to be invoked by event rule
        kickstart_queue = sqs.Queue(
            self, "kickstart_queue",
            visibility_timeout=Duration.seconds(60),
            dead_letter_queue=sqs.DeadLetterQueue(
                max_receive_count=3,
                queue=kickstart_dlq
            )
        )
        
        kickstart_queue.add_to_resource_policy(
            iam.PolicyStatement(
                actions=["sqs:SendMessage"],
                effect=iam.Effect.ALLOW,
                principals=[iam.ServicePrincipal("events.amazonaws.com")],
                resources=[kickstart_queue.queue_arn]
            )
        )

        # Add SSL enforcement policy to main queue
        kickstart_queue.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["sqs:*"],
                resources=[kickstart_queue.queue_arn],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )

        # Add SSL enforcement policy to DLQ
        kickstart_dlq.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["sqs:*"],
                resources=[kickstart_dlq.queue_arn],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )

        # Create KMS key for SSM parameter encryption
        ssm_kms_key = kms.Key(self, "SSMParameterKey",
            description="KMS key for SSM parameter encryption",
            enable_key_rotation=True
        )

        # Create SSM parameter store
        wave_capacity_param=ssm.StringParameter(self, "/kickstart/wave-capacity",
            description='Wave capacity for each migration wave',
            parameter_name="/kickstart/wave-capacity",
            string_value="Initial parameter value"
        ).parameter_name
        
        wave_ingest_filter_param=ssm.StringParameter(self, "/kickstart/wave-ingest-filter",
            description='Waves to ingest filter',
            parameter_name="/kickstart/wave-ingest-filter",
            string_value="Initial parameter value"
        ).parameter_name

        # Create access logs bucket for website bucket
        website_access_logs_bucket = s3.Bucket(self, "website_access_logs",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED
        )

        # Add SSL enforcement policy to access logs bucket
        website_access_logs_bucket.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["s3:*"],
                resources=[
                    website_access_logs_bucket.bucket_arn,
                    f"{website_access_logs_bucket.bucket_arn}/*"
                ],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )

        

        # Create Static website hosting s3 bucket
        kickstarter_website_bucket = s3.Bucket(self, id=f"website",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            server_access_logs_bucket=website_access_logs_bucket,
            server_access_logs_prefix="access-logs/",
            encryption=s3.BucketEncryption.S3_MANAGED
        )

        # Add SSL enforcement policy to website bucket
        kickstarter_website_bucket.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["s3:*"],
                resources=[
                    kickstarter_website_bucket.bucket_arn,
                    f"{kickstarter_website_bucket.bucket_arn}/*"
                ],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )


        # Create Cloudfront Distribution
        # origin_access_identity = cloudfront.OriginAccessIdentity(self, "OriginAccessIdentity") # Create an Origin Access Identity
        # kickstarter_website_bucket.grant_read(origin_access_identity)

        # oac = cloudfront.S3OriginAccessControl(self, "webBucktOac",
        #     signing=cloudfront.Signing.SIGV4_NO_OVERRIDE
        # )

        # s3_origin = origins.S3BucketOrigin.with_origin_access_control(kickstarter_website_bucket,
        #     origin_access_control=oac
        # )

        # Create access logs bucket for CloudFront logging bucket
        cloudfront_logs_access_bucket = s3.Bucket(self, "cloudfront_logs_access",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED
        )

        # Add SSL enforcement policy to CloudFront logs access bucket
        cloudfront_logs_access_bucket.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["s3:*"],
                resources=[
                    cloudfront_logs_access_bucket.bucket_arn,
                    f"{cloudfront_logs_access_bucket.bucket_arn}/*"
                ],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )

        # Create CloudFront logging bucket with access logging enabled
        cloudfront_logs_bucket = s3.Bucket(self, "cloudfront_logs",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            server_access_logs_bucket=cloudfront_logs_access_bucket,
            server_access_logs_prefix="cloudfront-logs-access/",
            object_ownership=s3.ObjectOwnership.BUCKET_OWNER_PREFERRED,
            encryption=s3.BucketEncryption.S3_MANAGED
        )

        # Add SSL enforcement policy to CloudFront logs bucket
        cloudfront_logs_bucket.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["s3:*"],
                resources=[
                    cloudfront_logs_bucket.bucket_arn,
                    f"{cloudfront_logs_bucket.bucket_arn}/*"
                ],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )


        # Create CSP Response Headers Policy
        csp_policy = cloudfront.ResponseHeadersPolicy(self, "CSPPolicy",
            security_headers_behavior=cloudfront.ResponseSecurityHeadersBehavior(
                content_security_policy=cloudfront.ResponseHeadersContentSecurityPolicy(
                    content_security_policy="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://unpkg.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https:; connect-src 'self' https://*.amazonaws.com",
                    override=True
                ),
                frame_options=cloudfront.ResponseHeadersFrameOptions(
                    frame_option=cloudfront.HeadersFrameOption.DENY,
                    override=True
                ),
                content_type_options=cloudfront.ResponseHeadersContentTypeOptions(
                    override=True
                ),
                referrer_policy=cloudfront.ResponseHeadersReferrerPolicy(
                    referrer_policy=cloudfront.HeadersReferrerPolicy.STRICT_ORIGIN_WHEN_CROSS_ORIGIN,
                    override=True
                )
            )
        )

        cf_distribution = cloudfront.Distribution(self, "KickStartDist",
            default_root_object="index.html",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3BucketOrigin.with_origin_access_control(
                    kickstarter_website_bucket,
                    origin_access_levels=[cloudfront.AccessLevel.READ, cloudfront.AccessLevel.WRITE]
                ),
                response_headers_policy=csp_policy
            ),
            enable_logging=True,
            log_includes_cookies=True,
            log_bucket=cloudfront_logs_bucket,
            minimum_protocol_version=cloudfront.SecurityPolicyProtocol.TLS_V1_2_2021
        )

        #Because using the default certificate so disabling the certificate error
        NagSuppressions.add_resource_suppressions(
            self.node.find_child("KickStartDist"),
            [
                {
                    "id": "AwsSolutions-CFR4",
                    "reason": "Using CloudFront default certificate for development environment. Custom certificate with domain would be used in production."
                }
            ]
        )


        
        # Distribution URL name
        kickstart_distribution_url = cf_distribution.distribution_domain_name

        # Create DynamoDB table for Application data
        kickstart_table = dynamodb.TableV2(self, f"apps_table_{self.stage}",
            partition_key=dynamodb.Attribute(name="appId", type=dynamodb.AttributeType.STRING),
            billing=dynamodb.Billing.on_demand(),
            point_in_time_recovery=True,
            encryption=dynamodb.TableEncryptionV2.aws_managed_key()
        )
        kickstart_table_name = kickstart_table.table_name

        # GSI for Apps table

        kickstart_table.add_global_secondary_index(
                index_name="EmailIndex",
                partition_key=dynamodb.Attribute(name="appOwnerEmail", type=dynamodb.AttributeType.STRING)
        )

        kickstart_table.add_global_secondary_index(
                index_name="WaveNumberIndex",
                partition_key=dynamodb.Attribute(name="waveNumber", type=dynamodb.AttributeType.STRING)
        )
        
        kickstart_table.add_global_secondary_index(
                index_name="MigrationStatusIndex",
                partition_key=dynamodb.Attribute(name="migrationStatus", type=dynamodb.AttributeType.STRING)
        )

        # Create DynamoDB table for delegated users
        delegated_user_table = dynamodb.TableV2(self, f"delegated_user_table_{self.stage}",
            partition_key=dynamodb.Attribute(name="userEmail", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="appId", type=dynamodb.AttributeType.STRING),
            billing=dynamodb.Billing.on_demand(),
            point_in_time_recovery=True,
            encryption=dynamodb.TableEncryptionV2.aws_managed_key()

        )
        delegated_user_table_name = delegated_user_table.table_name

        # GSI for delegated user table

        delegated_user_table.add_global_secondary_index(
                index_name="appIdIndex",
                partition_key=dynamodb.Attribute(name="appId", type=dynamodb.AttributeType.STRING)
        )

        # Create access logs bucket for ingest bucket
        ingest_access_logs_bucket = s3.Bucket(self, "ingest_access_logs",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED
        )

        # Add SSL enforcement policy to ingest access logs bucket
        ingest_access_logs_bucket.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["s3:*"],
                resources=[
                    ingest_access_logs_bucket.bucket_arn,
                    f"{ingest_access_logs_bucket.bucket_arn}/*"
                ],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )

        # Suppress server access logs requirement for access logs bucket
        NagSuppressions.add_resource_suppressions(
            ingest_access_logs_bucket,
            [
                {
                    "id": "AwsSolutions-S1",
                    "reason": "Access logs bucket does not require server access logging as it is used to store access logs from other buckets"
                }
            ]
        )

        # Create ingest spreadsheet data s3 bucket
        kickstart_ingest_bucket = s3.Bucket(self, id=f"ingest_bucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            server_access_logs_bucket=ingest_access_logs_bucket,
            server_access_logs_prefix="ingest-access-logs/",
            encryption=s3.BucketEncryption.S3_MANAGED,
            cors=[s3.CorsRule(
                allowed_origins=[f'https://{kickstart_distribution_url}'],
                allowed_methods=[s3.HttpMethods.PUT],
                allowed_headers=['Content-Type', 'Authorization']
            )]
        )

        # Add SSL enforcement policy to ingest bucket
        kickstart_ingest_bucket.add_to_resource_policy(
            iam.PolicyStatement(
                effect=iam.Effect.DENY,
                principals=[iam.AnyPrincipal()],
                actions=["s3:*"],
                resources=[
                    kickstart_ingest_bucket.bucket_arn,
                    f"{kickstart_ingest_bucket.bucket_arn}/*"
                ],
                conditions={
                    "Bool": {
                        "aws:SecureTransport": "false"
                    }
                }
            )
        )


        kickstart_ingest_bucket_name = kickstart_ingest_bucket.bucket_name
        
        # Lambda functions and aliases
        # CDK Param: pandas sdk
        pandas_layer=_lambda.LayerVersion.from_layer_version_arn(self, "ingest_app_data_layer", "arn:aws:lambda:us-east-1:336392948345:layer:AWSSDKPandas-Python313:4")
        
        # Create log group for ingest_app_data
        ingest_app_data_log_group = logs.LogGroup(self, "ingest_app_data_log_group",
            retention=logs.RetentionDays.ONE_MONTH,
            log_group_name="/aws/lambda/ingest_app_data",
        )

        # Create custom role for ingest app data function
        ingest_app_data_role = iam.Role(self, "ingest_app_data_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        ingest_app_data_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                ingest_app_data_log_group.log_group_arn
                # f"arn:aws:logs:{Aws.REGION}:{Aws.ACCOUNT_ID}:log-group:/aws/lambda/ingest_app_data*"
            ],
            actions=[
                "logs:CreateLogGroup",
                "logs:CreateLogStream", 
                "logs:PutLogEvents"
            ]
        ))

        # Suppress wildcard permission for CloudWatch logs
        # Random characters after "ingest_app_data*" are not known
        # Suppress wildcard permission for CloudWatch logs and S3 bucket objects
        # Suppress wildcard permission for CloudWatch logs, S3 bucket objects, and DynamoDB indexes
        NagSuppressions.add_resource_suppressions(
            ingest_app_data_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for Lambda CloudWatch logs as log stream names are dynamically generated",
                    "appliesTo": ["Resource::arn:aws:logs:<AWS::Region>:<AWS::AccountId>:log-group:/aws/lambda/ingest_app_data*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for S3 bucket objects to access all files within the bucket",
                    "appliesTo": ["Resource::<ingestbucket0022CD63.Arn>/*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
                    "appliesTo": ["Resource::<appstabledev25D0295E.Arn>/index/*"]
                }
            ]
        )



        # Function: Ingest app data from Excel spreadsheet
        ingest_app_data_function=_lambda.Function(self, "ingest_app_data",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/ingest_app_data"),
            layers=[pandas_layer],
            role=ingest_app_data_role,
            timeout=Duration.minutes(1),
            log_group=ingest_app_data_log_group,
            environment={
                "WAVE_INGEST_FILTERS": wave_ingest_filter_param,
                "ALLOWED_CORS_ORIGINS": '["https://kickstart.auth.us-east-1.amazoncognito.com"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]',
                "TABLE_NAME": kickstart_table_name
            }
        )
        # kickstart_ingest_bucket.grant_read_write(ingest_app_data_function)
        ingest_app_data_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                kickstart_ingest_bucket.bucket_arn,
                f"{kickstart_ingest_bucket.bucket_arn}/*"
            ],
            actions=[
                "s3:GetObject",
                "s3:PutObject",
                "s3:DeleteObject",
                "s3:ListBucket"
            ]
        ))
        # kickstart_table.grant_read_write_data(ingest_app_data_function)
        # With explicit permissions:
        ingest_app_data_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                kickstart_table.table_arn,
                f"{kickstart_table.table_arn}/index/*"
            ],
            actions=[
                "dynamodb:GetItem",
                "dynamodb:PutItem",
                "dynamodb:UpdateItem",
                "dynamodb:DeleteItem",
                "dynamodb:Query",
                "dynamodb:Scan"
            ]
        ))


        ingest_app_data_function.add_event_source(eventsources.S3EventSource(kickstart_ingest_bucket,
            events=[s3.EventType.OBJECT_CREATED],
            filters=[s3.NotificationKeyFilter(prefix="excel_files/", suffix=".xlsx")]
        ))

        # Create custom role for get_apps function
        get_apps_role = iam.Role(self, "get_apps_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )

        get_apps_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                f"arn:aws:logs:{Aws.REGION}:{Aws.ACCOUNT_ID}:log-group:/aws/lambda/get_apps*"
            ],
            actions=[
                "logs:CreateLogGroup",
                "logs:CreateLogStream", 
                "logs:PutLogEvents"
            ]
        ))

        # Function: Fetch app data from DynamoDB
        get_apps_function = _lambda.Function(self, f"get_apps",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/get_apps"),
            role=get_apps_role,
            environment={
                "TABLE_NAME": kickstart_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET"]'
            }
        )
        kickstart_table.grant_read_data(get_apps_function)
        
        # Create custom role for get_app_data function
        get_app_data_role = iam.Role(self, "get_app_data_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )

        get_app_data_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                f"arn:aws:logs:{Aws.REGION}:{Aws.ACCOUNT_ID}:log-group:/aws/lambda/get_apps_data*"
            ],
            actions=[
                "logs:CreateLogGroup",
                "logs:CreateLogStream", 
                "logs:PutLogEvents"
            ]
        ))

        # Suppress wildcard permission for get_app_data_role CloudWatch logs
        NagSuppressions.add_resource_suppressions(
            get_app_data_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for Lambda CloudWatch logs as log stream names are dynamically generated",
                    "appliesTo": ["Resource::arn:aws:logs:<AWS::Region>:<AWS::AccountId>:log-group:/aws/lambda/get_apps_data*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
                    "appliesTo": ["Resource::<appstabledev25D0295E.Arn>/index/*"]
                }
            ]
        )


        # Funtion: Get all apps data from DyanmoDB
        get_app_data_function = _lambda.Function(self, f"get_apps_data",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/get_app_data"),
            role=get_app_data_role,
            environment={
                "TABLE_NAME": kickstart_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET"]'
            }
        )
        kickstart_table.grant_read_data(get_app_data_function)
        
        # Function: Update app data in DynamoDB
        update_app_data_role = iam.Role(self, "update_app_data_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        update_app_data_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:logs:*:{self.account}:*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
        ))
        
        update_app_data_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:ses:{self.region}:{self.account}:identity/*"],
            actions=["ses:SendEmail"]
        ))

        # Suppress wildcard permission for update_app_data_role
        NagSuppressions.add_resource_suppressions(
            update_app_data_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for CloudWatch logs across regions",
                    "appliesTo": [f"Resource::arn:aws:logs:*:{self.account}:*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for SES verified identities",
                    "appliesTo": [f"Resource::arn:aws:ses:{self.region}:{self.account}:identity/*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
                    "appliesTo": ["Resource::<appstabledev25D0295E.Arn>/index/*"]
                }
            ]
        )


        update_app_data_function = _lambda.Function(self, f"update_apps_data",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="main.handler",
            role=update_app_data_role,
            code=_lambda.Code.from_asset("lambda/update_apps_data"),
            environment={
                "BUCKET_NAME": kickstart_ingest_bucket_name,
                "TABLE_NAME": kickstart_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]',
                "SENDER_EMAIL": "admin@company.com"  # Configure this with your organization's email
            }
        )
        kickstart_table.grant_read_write_data(update_app_data_function)
        
        # Create custom role for get_next_wave function
        get_next_wave_role = iam.Role(self, "get_next_wave_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )

        get_next_wave_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                f"arn:aws:logs:{Aws.REGION}:{Aws.ACCOUNT_ID}:log-group:/aws/lambda/get_next_wave*"
            ],
            actions=[
                "logs:CreateLogGroup",
                "logs:CreateLogStream", 
                "logs:PutLogEvents"
            ]
        ))        

        # Suppress wildcard permission for get_next_wave_role CloudWatch logs
        NagSuppressions.add_resource_suppressions(
            get_next_wave_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for Lambda CloudWatch logs as log stream names are dynamically generated",
                    "appliesTo": ["Resource::arn:aws:logs:<AWS::Region>:<AWS::AccountId>:log-group:/aws/lambda/get_next_wave*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
                    "appliesTo": ["Resource::<appstabledev25D0295E.Arn>/index/*"]
                }
            ]
        )


        # Function: Get next waveFunction
        get_next_wave_function = _lambda.Function(self, f"get_next_wave",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/get_next_wave"),
            role=get_next_wave_role,
            environment={
                "WAVE_CAPACITY": wave_capacity_param,
                "TABLE_NAME": kickstart_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )
        kickstart_table.grant_read_write_data(get_next_wave_function)
        
        # Function: Get app data upload url
        get_app_data_upload_url_function_role = iam.Role(self, "get_app_data_upload_url_function_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        get_app_data_upload_url_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:logs:*:{self.account}:*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
        ))
        
        get_app_data_upload_url_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:ses:{self.region}:{self.account}:identity/*"],
            actions=["ses:SendEmail"]
        ))

        get_app_data_upload_url_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                f"{kickstart_ingest_bucket.bucket_arn}/*",
                kickstart_ingest_bucket.bucket_arn
                ],
            actions=[
                    "s3:PutObject"
                    ]
        ))

        # Suppress wildcard permission for get_app_data_upload_url_function_role
        NagSuppressions.add_resource_suppressions(
            get_app_data_upload_url_function_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for CloudWatch logs across regions",
                    "appliesTo": [f"Resource::arn:aws:logs:*:{self.account}:*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for SES verified identities",
                    "appliesTo": [f"Resource::arn:aws:ses:{self.region}:{self.account}:identity/*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for S3 bucket objects to access all files within the bucket",
                    "appliesTo": ["Resource::<ingestbucket0022CD63.Arn>/*"]
                }
            ]
        )



        get_app_data_upload_url_function = _lambda.Function(self, f"get_app_data_upload_url",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="main.handler",
            role=get_app_data_upload_url_function_role,
            code=_lambda.Code.from_asset("lambda/get_app_data_upload_url"),
            environment={
                "BUCKET_NAME": kickstart_ingest_bucket_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )
        
        # Function: Function to send reminder emails
        reminder_lambda_role = iam.Role(self, "reminder_lambda_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        reminder_lambda_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:ses:{self.region}:{self.account}:identity/*"],
            actions=["ses:SendEmail"]
        ))
        
        # Suppress wildcard permission for reminder_lambda_role
        NagSuppressions.add_resource_suppressions(
            reminder_lambda_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for SES verified identities",
                    "appliesTo": [f"Resource::arn:aws:ses:{self.region}:{self.account}:identity/*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
                    "appliesTo": ["Resource::<appstabledev25D0295E.Arn>/index/*"]
                }
            ]
        )


        reminder_app_function = _lambda.Function(self, f"reminder_app",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/email_notifications"),
            role=reminder_lambda_role,
            environment={
                "TABLE_NAME": kickstart_table.table_name,
                "SENDER_EMAIL": "admin@company.com"  # Configure this with your organization's email
            }
        )
        
        kickstart_table.grant_read_write_data(reminder_app_function)

        # Invoke migration status report function every day at 5 AM to generate the report.
        events.Rule(self, "reminder_email_scheduled_event",
            schedule=events.Schedule.cron(minute="0", hour="5", day="*", month="*"),
            targets=[targets.LambdaFunction(reminder_app_function)]
        )
        
        # Function: Report URL generation code
        generate_report_url_function_role = iam.Role(self, "generate_report_url_function_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        generate_report_url_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:logs:*:{self.account}:*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
        ))
        
        generate_report_url_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                kickstart_ingest_bucket.bucket_arn,
                f"{kickstart_ingest_bucket.bucket_arn}/*"
            ],
            actions=[
                "s3:GetObject",
                "s3:PutObject",
                "s3:GetObjectVersion"
            ]
        ))

        # Suppress wildcard permission for generate_report_url_function_role
        NagSuppressions.add_resource_suppressions(
            generate_report_url_function_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for CloudWatch logs across regions",
                    "appliesTo": [f"Resource::arn:aws:logs:*:{self.account}:*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for S3 bucket objects to access all files within the bucket",
                    "appliesTo": ["Resource::<ingestbucket0022CD63.Arn>/*"]
                }
            ]
        )


        generate_report_url_function = _lambda.Function(self, f"generate_report_url",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="generate_report_url.handler",
            code=_lambda.Code.from_asset("lambda/reports"),
            layers=[pandas_layer],
            role=generate_report_url_function_role,
            environment={
                "BUCKET_NAME": kickstart_ingest_bucket_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )

        # Function: Migration status report generation function
        migration_status_report_function_role = iam.Role(self, "migration_status_report_function_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        migration_status_report_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:logs:*:{self.account}:*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
        ))
        
        migration_status_report_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                kickstart_table.table_arn,
                f"{kickstart_table.table_arn}/index/*"
            ],
            actions=[
                "dynamodb:Query",
                "dynamodb:Scan",
                "dynamodb:GetItem"
            ]
        ))
        
        migration_status_report_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                kickstart_ingest_bucket.bucket_arn,
                f"{kickstart_ingest_bucket.bucket_arn}/*"
            ],
            actions=[
                "s3:GetObject",
                "s3:PutObject"
            ]
        ))

        # Suppress wildcard permission for migration_status_report_function_role
        NagSuppressions.add_resource_suppressions(
            migration_status_report_function_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for CloudWatch logs across regions",
                    "appliesTo": [f"Resource::arn:aws:logs:*:{self.account}:*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
                    "appliesTo": ["Resource::<appstabledev25D0295E.Arn>/index/*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for S3 bucket objects to access all files within the bucket",
                    "appliesTo": ["Resource::<ingestbucket0022CD63.Arn>/*"]
                }
            ]
        )


        migration_status_report_function = _lambda.Function(self, f"migration_status_report_function",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="migration_status_report.handler",
            code=_lambda.Code.from_asset("lambda/reports"),
            memory_size=1024,
            timeout=Duration.minutes(2),
            layers=[pandas_layer],
            role=migration_status_report_function_role,
            environment={
                "TABLE_NAME": kickstart_table_name,
                "BUCKET_NAME": kickstart_ingest_bucket_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )

        # Invoke migration status report function every day at 5 AM to generate the report.
        events.Rule(self, "migration_status_report_scheduled_event",
            schedule=events.Schedule.cron(minute="0", hour="5", day="*", month="*"),
            targets=[targets.LambdaFunction(migration_status_report_function)]
        )

        # Function: Add delegate user
        delegate_user_add_function_role = iam.Role(self, "delegate_user_add_function_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        delegate_user_add_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:logs:*:{self.account}:*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
        ))
        
        delegate_user_add_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[delegated_user_table.table_arn],
            actions=["dynamodb:PutItem"]
        ))
        
        delegate_user_add_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:ses:{self.region}:{self.account}:identity/*"],
            actions=["ses:SendEmail"]
        ))

        # Suppress wildcard permission for delegate_user_add_function_role
        NagSuppressions.add_resource_suppressions(
            delegate_user_add_function_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for CloudWatch logs across regions",
                    "appliesTo": [f"Resource::arn:aws:logs:*:{self.account}:*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for SES verified identities",
                    "appliesTo": [f"Resource::arn:aws:ses:{self.region}:{self.account}:identity/*"]
                }
            ]
        )


        delegate_user_add_function = _lambda.Function(self, f"delegate_add_user",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="add_user.handler",
            code=_lambda.Code.from_asset("lambda/delegated_user_management"),
            role=delegate_user_add_function_role,
            environment={
                "TABLE_NAME": delegated_user_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]',
                "SENDER_EMAIL": "admin@company.com"  # Configure this with your organization's email
            }
        )

        # Function: Delete delegate user
        delegate_user_del_function_role = iam.Role(self, "delegate_user_del_function_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        delegate_user_del_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[f"arn:aws:logs:*:{self.account}:*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
        ))
        
        delegate_user_del_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[delegated_user_table.table_arn],
            actions=[
                "dynamodb:DeleteItem",
                "dynamodb:GetItem"
            ]
        ))

        # Suppress wildcard permission for delegate_user_del_function_role
        NagSuppressions.add_resource_suppressions(
            delegate_user_del_function_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for CloudWatch logs across regions",
                    "appliesTo": [f"Resource::arn:aws:logs:*:{self.account}:*"]
                }
            ]
        )

        delegate_user_del_function = _lambda.Function(self, f"delegate_user_del_function",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="delete_user.handler",
            code=_lambda.Code.from_asset("lambda/delegated_user_management"),
            role=delegate_user_del_function_role,
            environment={
                "TABLE_NAME": delegated_user_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )

        # Function: Get delegate user
        delegate_user_get_function_role = iam.Role(self, "delegate_user_get_function_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )

        delegate_user_get_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                f"arn:aws:logs:{Aws.REGION}:{Aws.ACCOUNT_ID}:log-group:/aws/lambda/delegate_user_get_function*"
            ],
            actions=[
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ]
        ))        
        
        delegate_user_get_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=[
                delegated_user_table.table_arn,
                f"{delegated_user_table.table_arn}/index/*"
            ],
            actions=[
                "dynamodb:GetItem",
                "dynamodb:Query",
                "dynamodb:Scan"
            ]
        ))

        # Suppress wildcard permission for delegate_user_get_function_role
        NagSuppressions.add_resource_suppressions(
            delegate_user_get_function_role.node.find_child("DefaultPolicy"),
            [
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for Lambda CloudWatch logs as log stream names are dynamically generated",
                    "appliesTo": ["Resource::arn:aws:logs:<AWS::Region>:<AWS::AccountId>:log-group:/aws/lambda/delegate_user_get_function*"]
                },
                {
                    "id": "AwsSolutions-IAM5",
                    "reason": "Wildcard permission required for DynamoDB table indexes to access Global Secondary Indexes",
                    "appliesTo": ["Resource::<delegatedusertabledevDD3CA46A.Arn>/index/*"]
                }
            ]
        )


        delegate_user_get_function = _lambda.Function(self, f"delegate_user_get_function",
            runtime=_lambda.Runtime.PYTHON_3_13,
            handler="get_user.handler",
            code=_lambda.Code.from_asset("lambda/delegated_user_management"),
            role=delegate_user_get_function_role,
            environment={
                "TABLE_NAME": delegated_user_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )

        # Import User Pool from Cognito stack
        user_pool = cognito.UserPool.from_user_pool_id(
            self, "ImportedUserPool", 
            Fn.import_value("kickstart-user-pool-id")
        )

        # Create Cognito User Pool Authorizer
        cognito_authorizer = apigw.CognitoUserPoolsAuthorizer(
            self, "CognitoAuthorizer",
            cognito_user_pools=[user_pool]
        )

        # Define the REST API
        api = apigw.RestApi(self, f"migration_kickstart_api_{self.stage}",
            deploy=False,
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=apigw.Cors.ALL_METHODS 
            )
            # default_cors_preflight_options=apigw.CorsOptions(
            #     allow_origins=[f"https://d1jv91bftd30b0.cloudfront.net"],
            #     allow_methods=apigw.Cors.ALL_METHODS,
            #     allow_headers=["Content-Type", "Authorization", "X-Amz-Date", "X-Api-Key", "X-Amz-Security-Token"]
            # )
        )

        # Suppress Cognito authorizer requirement for API Gateway methods
        # NagSuppressions.add_resource_suppressions(
        #     api,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API uses IAM authorization instead of Cognito User Pool authorizer for programmatic access and integration with AWS services"
        #         }
        #     ]
        # )

        # Add request validator
        api.add_request_validator("RequestValidator",
            validate_request_body=True,
            validate_request_parameters=True
        )
        
        # Define GET method for /apps
        get_apps_resource = api.root.add_resource("apps")
        stage_info_get_method = get_apps_resource.add_method("GET",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_apps_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for GET /apps method
        # NagSuppressions.add_resource_suppressions(
        #     stage_info_get_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        get_apps_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=stage_info_get_method.http_method,
                path=get_apps_resource.path,
            )
        )
        
        # Define GET method for /apps/{appId}
        get_apps_data_resource = get_apps_resource.add_resource("{appId}")
        stage_info_get_method = get_apps_data_resource.add_method("GET",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_app_data_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for this specific method
        # NagSuppressions.add_resource_suppressions(
        #     stage_info_get_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        get_app_data_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=stage_info_get_method.http_method,
                path=get_apps_data_resource.path,
            )
        )
        
        # Define PUT method for /apps/{appId}
        update_app_data_method = get_apps_data_resource.add_method("PUT",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{update_app_data_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for PUT /apps/{appId} method
        # NagSuppressions.add_resource_suppressions(
        #     update_app_data_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        update_app_data_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=update_app_data_method.http_method,
                path=get_apps_data_resource.path,
            )
        )
        
        # Define GET method for /apps/{appId}/nextWave
        
        next_wave_resource=get_apps_data_resource.add_resource("nextwave")
        next_wave_method=next_wave_resource.add_method("GET",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_app_data_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for GET /apps/{appId}/nextwave method
        # NagSuppressions.add_resource_suppressions(
        #     next_wave_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        get_next_wave_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=next_wave_method.http_method,
                path=next_wave_resource.path,
            )
        )
        
        # Define GET method for /appDataUploadURL
        get_app_data_upload_url_resource = api.root.add_resource("appDataUploadURL")
        get_app_data_upload_url_method = get_app_data_upload_url_resource.add_method("GET",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_app_data_upload_url_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for GET /appDataUploadURL method
        # NagSuppressions.add_resource_suppressions(
        #     get_app_data_upload_url_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )


        get_app_data_upload_url_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=get_app_data_upload_url_method.http_method,
                path=get_app_data_upload_url_resource.path,
            )
        )
        # Define GET resource for /reports and {reportName}
        reports_resource = api.root.add_resource("reports")
        generate_report_url_report_resource = reports_resource.add_resource("{reportName}")
        reports_method = generate_report_url_report_resource.add_method("GET",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{generate_report_url_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for GET /reports/{reportName} method
        # NagSuppressions.add_resource_suppressions(
        #     reports_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        generate_report_url_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=reports_method.http_method,
                path=generate_report_url_report_resource.path,
            )
        )

        # Define POST resource to add delegated /user
        delegate_user_resource = api.root.add_resource("user")
        delegate_user_add_function_method = delegate_user_resource.add_method("POST",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{delegate_user_add_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for POST /user method
        # NagSuppressions.add_resource_suppressions(
        #     delegate_user_add_function_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        delegate_user_add_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=delegate_user_add_function_method.http_method,
                path=delegate_user_resource.path,
            )
        )

        # Define DELETE resource to delete delegated /user
        delegate_user_del_function_method = delegate_user_resource.add_method("DELETE",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{delegate_user_del_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for DELETE /user method
        # NagSuppressions.add_resource_suppressions(
        #     delegate_user_del_function_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        delegate_user_del_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=delegate_user_del_function_method.http_method,
                path=delegate_user_resource.path,
            )
        )

        # delegate_user_get_function
        # Define DELETE resource to delete delegated /user
        delegate_user_get_function_method = delegate_user_resource.add_method("GET",
            authorization_type=apigw.AuthorizationType.COGNITO,
            authorizer=cognito_authorizer,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{delegate_user_get_function.function_arn}/invocations",
            )
        )

        # Suppress Cognito authorizer requirement for GET /user method
        # NagSuppressions.add_resource_suppressions(
        #     delegate_user_get_function_method,
        #     [
        #         {
        #             "id": "AwsSolutions-COG4",
        #             "reason": "API method uses IAM authorization for programmatic access instead of Cognito User Pool authorizer"
        #         }
        #     ]
        # )

        delegate_user_get_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=delegate_user_get_function_method.http_method,
                path=delegate_user_resource.path,
            )
        )

        # Rest API Deployment.
        deployment = apigw.Deployment(self, f"{self.stage}ApiDeployment", api=api)  
        apigw.Stage(self, f"{self.stage}ApiStage",
            deployment=deployment,
            stage_name=self.stage,
            access_log_destination=apigw.LogGroupLogDestination(
                logs.LogGroup(self, f"{self.stage}ApiLogGroup")
            ),
            access_log_format=apigw.AccessLogFormat.clf(),
            logging_level=apigw.MethodLoggingLevel.INFO
        )

        # Define outputs
        CfnOutput(self, "CloudFrontDistributionId",
                  value=cf_distribution.distribution_id,
                  description="CloudFront Distribution ID")
        
        CfnOutput(self, "ApiHostUrl", 
            value=f"{api.rest_api_id}.execute-api.{Aws.REGION}.amazonaws.com",
            description="API Host URL"
        )

        CfnOutput(self, "KickStartWebsiteBucketName",
                  value=kickstarter_website_bucket.bucket_name,
                  description="KickStart Website Bucket Name"
        )