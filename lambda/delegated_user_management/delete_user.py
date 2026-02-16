import boto3
import os
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ddb_client = boto3.resource('dynamodb')

def handler(event, context):
    logger.info(f"Event is: {json.dumps(event)}")
    
    table = ddb_client.Table(os.environ["TABLE_NAME"])
    body = json.loads(event['body'])
    email_list = body.get('email')
    appId = body.get('appId')
    
    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]

    try:
        for email in email_list:
            logger.info(f"Deleting delegated user {email} for appId {appId}")
            response = table.delete_item(Key={
                "userEmail": email,
                "appId": appId
            })
            last_record_response = response['ResponseMetadata']['HTTPStatusCode']
        message = f"Delegated user(s) deleted successfully: {email_list}"
        if last_record_response == 200:
            logger.info("User deleted successfully.")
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