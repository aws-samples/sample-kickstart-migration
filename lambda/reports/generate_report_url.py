import json
import boto3
import logging
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client('s3')

def handler(event, context):
    logger.info('## EVENT')
    logger.info(json.dumps(event))
    
    expiration = '120'
    
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]

    payload = {
                "statusCode": 400,
                "headers": {
                    "X-Requested-With": "*",
                    "Access-Control-Allow-Headers": "Content-Type,Authorization",
                    "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else allowlisted_domains[0] if allowlisted_domains else "*",
                    "Access-Control-Allow-Methods": allowlisted_methods,
                },
                "body": "Could not generate the download url"
            }

    if "migrationStatus" in event["path"]:
        response = s3_client.generate_presigned_url('get_object',
                                                    Params={'Bucket': os.environ["BUCKET_NAME"],
                                                            'Key': 'reports/Migration-Status-Report.csv'
                                                            },
                                                    ExpiresIn=expiration,
                                                    )
        payload["statusCode"] = 200
        payload["body"] = json.dumps(response)

    if payload["statusCode"] == 200:
        return {
            'statusCode': 200,
            "headers": {
                "X-Requested-With": "*",
                "Access-Control-Allow-Headers": "Content-Type,Authorization",
                "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else allowlisted_domains[0] if allowlisted_domains else "*",
                "Access-Control-Allow-Methods": allowlisted_methods,
            },

            'body': payload["body"]
        }
    else:
        return payload