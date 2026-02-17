import boto3
import os
import json
import logging
import html

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ddb_client = boto3.resource("dynamodb")
ses_client = boto3.client('ses')

def send_email(toAddress, subject, message):
    try:
        response = ses_client.send_email(
            Destination = {
                'ToAddresses': [toAddress],
            },
            Message = {
                'Body': {
                    'Html': {
                        'Charset': 'UTF-8',
                        'Data': message,
                    },
                },
                'Subject': {
                    'Charset': 'UTF-8',
                    'Data': subject,
                },
            },
            Source = os.environ.get('SENDER_EMAIL', 'admin@company.com'), # Configurable sender email
        )
        return response
    except Exception as e:
        logger.info(e)

def handler(event, context):
    logger.info(f"Event is: {json.dumps(event)}")
    table = ddb_client.Table(os.environ["TABLE_NAME"])
    body = json.loads(event["body"])
    email_list = body.get("email")
    appId = body.get("appId")
    appName = body.get("appName")
    
    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]
    try:
        for email in email_list:
            response = table.put_item(Item={
                "userEmail": email,
                "appId": appId
            })
            if response["ResponseMetadata"]["HTTPStatusCode"] == 200:
                logger.info(f"Email {email} added for App Id {appId}")
                logger.info(f"Sending delegation email to {email} for {appName} (App Id {appId})")
                # Use template-based HTML construction to prevent XSS
                from string import Template
                
                # Sanitize user inputs
                safe_app_name = html.escape(str(appName))
                safe_app_id = html.escape(str(appId))
                
                # Use template for safe HTML construction
                email_template = Template("""
                        <html>
                        <head></head>
                        <body>
                        Hello,
                        <br>
                        <br>You are assigned as the delegated owner for Application $app_name ($app_id).
                        Check more details in the Migration Kickstart tool.
                        <br> If you have any questions, please do not hesitate to reach out to the migration planning team.
                        <br>
                        Please visit the Migration Kickstart tool to review and accept the migration. <br>
                        <br>
                        Regards, <br>
                        <br>
                        Thanks, <br>
                        Migration Team <br>
                        </body>
                        </html>
                        
                        """)
                
                msg = email_template.substitute(
                    app_name=safe_app_name,
                    app_id=safe_app_id
                )
                
                subject = f"CPO KickStart: Delegated user added for {safe_app_name} ({safe_app_id})"
                email_response = send_email(email, subject, msg)
                logger.info(f'Message id is {email_response}.')
                
            last_record_response = response["ResponseMetadata"]["HTTPStatusCode"]
        message = f"Delegated user(s) added successfully: {email_list}"
        if last_record_response == 200:
            return {
                "statusCode": 200,
                "headers": {
                    "X-Requested-With": "*",
                    "Access-Control-Allow-Headers": "Content-Type,Authorization",
                    "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else allowlisted_domains[0] if allowlisted_domains else "*",
                    "Access-Control-Allow-Methods": allowlisted_methods,
                },
                "body": json.dumps({"message": message})
            }
    except Exception as e:
        logger.info(e)