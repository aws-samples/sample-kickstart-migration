import boto3
import os
import json
import logging
from boto3.dynamodb.conditions import Key

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ddb_resource = boto3.resource("dynamodb")
table = ddb_resource.Table(os.environ["TABLE_NAME"])

def queryIndex(indexName, key, eqString):
        query_response = table.query(
            IndexName = indexName,
            KeyConditionExpression=Key(key).eq(str(eqString))
        )
        return query_response

def handler(event, context):
    logger.info(f"Event is: {json.dumps(event)}")
    
    appId = event['queryStringParameters'].get('appId')
    email = event['queryStringParameters'].get('email')

    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]
    
    try:
        if email:
            delegated_apps = table.query(KeyConditionExpression=Key("userEmail").eq(email))
            return {
                "statusCode": 200,
                "headers": {
                    "X-Requested-With": "*",
                    "Access-Control-Allow-Headers": "Content-Type,Authorization",
                    "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else allowlisted_domains[0] if allowlisted_domains else "*",
                    "Access-Control-Allow-Methods": allowlisted_methods,
                },
                "body": json.dumps(delegated_apps)
            }
        else:
            delegated_users = queryIndex("appIdIndex", "appId", appId)
            return {
                "statusCode": 200,
                "headers": {
                    "X-Requested-With": "*",
                    "Access-Control-Allow-Headers": "Content-Type,Authorization",
                    "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else allowlisted_domains[0] if allowlisted_domains else "*",
                    "Access-Control-Allow-Methods": allowlisted_methods,
                },
                "body": json.dumps(delegated_users)
        }
    except Exception as e:
        logger.info(e)