import boto3
import os
import json
from boto3.dynamodb.conditions import Key
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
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
        appIds_param = event["queryStringParameters"]['appIds']
        logger.info("Looking up specified apps: "+ appIds_param)
        if appIds_param.strip():  # Check if appIds is not empty
            appIds = appIds_param.split(",")
            response = []
            for appId in appIds:
                if appId.strip():  # Skip empty appIds
                    response.append(table.query(
                        KeyConditionExpression=Key('appId').eq(appId.strip())
                    ))
        else:
            logger.info("Empty appIds parameter, doing a table scan.")
            response = table.scan()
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
                "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else allowlisted_domains[0] if allowlisted_domains else "*",
                "Access-Control-Allow-Methods": allowlisted_methods,
            },
            "body": json.dumps(response)
    }