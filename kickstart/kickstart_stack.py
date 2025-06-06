from aws_cdk import (
    Stack, Aws, CfnOutput,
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
    aws_sqs as sqs
)
from constructs import Construct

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


        # Create SQS queue with policy to be invoked by event rule
        kickstart_queue = sqs.Queue(
            self, "kickstart_queue",
            visibility_timeout=Duration.seconds(60)
        )
        
        kickstart_queue.add_to_resource_policy(
            iam.PolicyStatement(
                actions=["sqs:SendMessage"],
                effect=iam.Effect.ALLOW,
                principals=[iam.ServicePrincipal("events.amazonaws.com")],
                resources=[kickstart_queue.queue_arn]
            )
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

        # Create Static website hosting s3 bucket
        kickstarter_website_bucket = s3.Bucket(self, id=f"website",
          block_public_access=s3.BlockPublicAccess.BLOCK_ALL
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

        cf_distribution = cloudfront.Distribution(self, "KickStartDist",
            default_root_object="index.html",
            default_behavior=cloudfront.BehaviorOptions(
                # origin=origins.S3Origin(kickstarter_website_bucket, origin_access_identity=origin_access_identity)
                # origin = origins.S3Origin.with_origin_access_control(kickstarter_website_bucket)
                # origin = origins.S3Origin(kickstarter_website_bucket)
                origin=origins.S3BucketOrigin.with_origin_access_control(
                    kickstarter_website_bucket,
                    origin_access_levels=[cloudfront.AccessLevel.READ, cloudfront.AccessLevel.WRITE]
                    )  
            ),
            enable_logging=True,
            log_includes_cookies=True
        )
        
        # Distribution URL name
        kickstart_distribution_url = cf_distribution.distribution_domain_name

        # Create DynamoDB table for Application data
        kickstart_table = dynamodb.TableV2(self, f"apps_table_{self.stage}",
            partition_key=dynamodb.Attribute(name="appId", type=dynamodb.AttributeType.STRING),
            billing=dynamodb.Billing.on_demand(),
            point_in_time_recovery=True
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
            point_in_time_recovery=True
        )
        delegated_user_table_name = delegated_user_table.table_name

        # GSI for delegated user table

        delegated_user_table.add_global_secondary_index(
                index_name="appIdIndex",
                partition_key=dynamodb.Attribute(name="appId", type=dynamodb.AttributeType.STRING)
        )

        # Create ingest spreadsheet data s3 bucket
        kickstart_ingest_bucket = s3.Bucket(self, id=f"ingest_bucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            cors=[s3.CorsRule(
                allowed_origins=[f'https://{kickstart_distribution_url}'],
                allowed_methods=[s3.HttpMethods.PUT],
                allowed_headers=['Content-Type', 'Authorization']
            )]
        )

        kickstart_ingest_bucket_name = kickstart_ingest_bucket.bucket_name
        
        # Lambda functions and aliases
        # CDK Param: pandas sdk
        pandas_layer=_lambda.LayerVersion.from_layer_version_arn(self, "ingest_app_data_layer", "arn:aws:lambda:us-east-1:336392948345:layer:AWSSDKPandas-Python311:12")
        
        # Function: Ingest app data from Excel spreadsheet
        ingest_app_data_function=_lambda.Function(self, "ingest_app_data",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/ingest_app_data"),
            layers=[pandas_layer],
            timeout=Duration.minutes(1),
            environment={
                "WAVE_INGEST_FILTERS": wave_ingest_filter_param,
                "ALLOWED_CORS_ORIGINS": '["https://kickstart.auth.us-east-1.amazoncognito.com"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]',
                "TABLE_NAME": kickstart_table_name
            }
        )
        kickstart_ingest_bucket.grant_read_write(ingest_app_data_function)
        kickstart_table.grant_read_write_data(ingest_app_data_function)

        ingest_app_data_function.add_event_source(eventsources.S3EventSource(kickstart_ingest_bucket,
            events=[s3.EventType.OBJECT_CREATED],
            filters=[s3.NotificationKeyFilter(prefix="excel_files/", suffix=".xlsx")]
        ))

        # Function: Fetch app data from DynamoDB
        get_apps_function = _lambda.Function(self, f"get_apps",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/get_apps"),
            environment={
                "TABLE_NAME": kickstart_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET"]'
            }
        )
        kickstart_table.grant_read_data(get_apps_function)
        
        # Funtion: Get all apps data from DyanmoDB
        get_app_data_function = _lambda.Function(self, f"get_apps_data",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/get_app_data"),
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
            resources=["*"],
            actions=[
                    "ses:SendEmail",
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
        ))

        update_app_data_function = _lambda.Function(self, f"update_apps_data",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="main.handler",
            role=update_app_data_role,
            code=_lambda.Code.from_asset("lambda/update_apps_data"),
            environment={
                "BUCKET_NAME": kickstart_ingest_bucket_name,
                "TABLE_NAME": kickstart_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )
        kickstart_table.grant_read_write_data(update_app_data_function)
        
        # Function: Get next waveFunction
        get_next_wave_function = _lambda.Function(self, f"get_next_wave",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/get_next_wave"),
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
            resources=["*"],
            actions=[
                    "ses:SendEmail",
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents"
                    ]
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

        get_app_data_upload_url_function = _lambda.Function(self, f"get_app_data_upload_url",
            runtime=_lambda.Runtime.PYTHON_3_12,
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
            resources=["*"],
            actions=["ses:SendEmail"]
        ))
        
        reminder_app_function = _lambda.Function(self, f"reminder_app",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="main.handler",
            code=_lambda.Code.from_asset("lambda/email_notifications"),
            role=reminder_lambda_role,
            environment={
                "TABLE_NAME": kickstart_table.table_name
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
            resources=["*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents",
                    "s3:*"
                    ]
        ))

        generate_report_url_function = _lambda.Function(self, f"generate_report_url",
            runtime=_lambda.Runtime.PYTHON_3_11,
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
            resources=["*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents",
                    "s3:*",
                    "dynamodb:*"
                    ]
        ))

        migration_status_report_function = _lambda.Function(self, f"migration_status_report_function",
            runtime=_lambda.Runtime.PYTHON_3_11,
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
            resources=["*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents",
                    "dynamodb:PutItem",
                    "ses:SendEmail"
                    ]
        ))

        delegate_user_add_function = _lambda.Function(self, f"delegate_add_user",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="add_user.handler",
            code=_lambda.Code.from_asset("lambda/delegated_user_management"),
            role=delegate_user_add_function_role,
            environment={
                "TABLE_NAME": delegated_user_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )

        # Function: Delete delegate user
        delegate_user_del_function_role = iam.Role(self, "delegate_user_del_function_role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com")
        )
        
        delegate_user_del_function_role.add_to_policy(iam.PolicyStatement(
            effect=iam.Effect.ALLOW,
            resources=["*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents",
                    "dynamodb:*"
                    ]
        ))

        delegate_user_del_function = _lambda.Function(self, f"delegate_user_del_function",
            runtime=_lambda.Runtime.PYTHON_3_11,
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
            resources=["*"],
            actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents",
                    "dynamodb:*"
                    ]
        ))

        delegate_user_get_function = _lambda.Function(self, f"delegate_user_get_function",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="get_user.handler",
            code=_lambda.Code.from_asset("lambda/delegated_user_management"),
            role=delegate_user_get_function_role,
            environment={
                "TABLE_NAME": delegated_user_table_name,
                "ALLOWED_CORS_ORIGINS": f'["https://{kickstart_distribution_url}"]',
                "ALLOWED_CORS_METHODS": '["GET", "PUT", "OPTIONS"]'
            }
        )
        
        # Define the REST API
        api = apigw.RestApi(self, f"migration_kickstart_api_{self.stage}",
            deploy=False,
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=apigw.Cors.ALL_METHODS 
            )
        )
        
        # Define GET method for /apps
        get_apps_resource = api.root.add_resource("apps")
        stage_info_get_method = get_apps_resource.add_method("GET",
            # authorization_type=apigw.AuthorizationType.IAM,
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_apps_function.function_arn}/invocations",
            )
        )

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
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_app_data_function.function_arn}/invocations",
            )
        )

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
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{update_app_data_function.function_arn}/invocations",
            )
        )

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
            # authorization_type=apigw.AuthorizationType.IAM,
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_app_data_function.function_arn}/invocations",
            )
        )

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
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{get_app_data_upload_url_function.function_arn}/invocations",
            )
        )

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
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{generate_report_url_function.function_arn}/invocations",
            )
        )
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
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{delegate_user_add_function.function_arn}/invocations",
            )
        )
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
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{delegate_user_del_function.function_arn}/invocations",
            )
        )
        delegate_user_del_function.add_permission(f"{self.stage}StageInvokeAliasPermission",
            principal=iam.ServicePrincipal("apigateway.amazonaws.com"),
            action="lambda:InvokeFunction",
            source_arn=api.arn_for_execute_api(
                method=delegate_user_del_function_method.http_method,
                path=delegate_user_resource.path,
            )
        )

        delegate_user_get_function
        # Define DELETE resource to delete delegated /user
        delegate_user_get_function_method = delegate_user_resource.add_method("GET",
            authorization_type=None,
            integration=apigw.AwsIntegration(
                service="lambda",
                region=Aws.REGION,
                proxy=True,
                path=f"2015-03-31/functions/{delegate_user_get_function.function_arn}/invocations",
            )
        )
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