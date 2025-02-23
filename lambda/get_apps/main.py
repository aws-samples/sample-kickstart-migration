import boto3
import os
import json
from boto3.dynamodb.conditions import Key
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    logger.info('## EVENT')
    logger.info(event)
    client = boto3.resource('dynamodb')
    table = client.Table(os.environ["TABLE_NAME"])

    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]

    if event['queryStringParameters'] is not None and 'email' in event['queryStringParameters']:
        email = event["queryStringParameters"]['email']
        logger.info("Looking up apps for app owner email: "+ email)
        response = table.query(
            IndexName='EmailIndex',
            KeyConditionExpression=Key('appOwnerEmail').eq(email)
        )
    elif event['queryStringParameters'] is not None and 'appIds' in event['queryStringParameters']:
        logger.info("Looking up specified apps: "+ event["queryStringParameters"]['appIds'])
        appIds = event["queryStringParameters"]['appIds'].split(",")
        response = []
        for appId in appIds:
            response.append(table.query(
                KeyConditionExpression=Key('appId').eq(appId)
            ))
    else:
        logger.info("No WWID and appIds passed in, doing a table scan.")
        response = table.scan(
            # FilterExpression=Attr("migrationStatus").eq("acceptMigration")
        )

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