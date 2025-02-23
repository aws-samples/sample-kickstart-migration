import boto3
import os
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    logger.info('## EVENT')
    logger.info(event)
    client = boto3.resource('dynamodb')
    table = client.Table(os.environ["TABLE_NAME"])
    app_id = event['pathParameters']['appId']

    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]

    response = table.get_item(Key={
        "appId": app_id,
    })
    return {
            "statusCode": 200,
            "headers": {
                "X-Requested-With": "*",
                "Access-Control-Allow-Headers": "Content-Type,Authorization",
                "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else None,
                "Access-Control-Allow-Methods": allowlisted_methods,
            },
            "body": json.dumps(response)
    }