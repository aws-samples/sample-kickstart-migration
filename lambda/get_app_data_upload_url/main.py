import json
import boto3
import logging
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):

    s3_client = boto3.client('s3')
    content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    expiration = '60'
    bucket_name = os.environ["BUCKET_NAME"]
    object_name = event['queryStringParameters']['fileName']

    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]

    response = s3_client.generate_presigned_url('put_object',
                                                Params={'Bucket': bucket_name,
                                                        'Key': 'excel_files/'+object_name,
                                                        'ContentType': content_type
                                                        },
                                                ExpiresIn=expiration,
                                                HttpMethod='PUT'
                                                )

    return {
        'statusCode': 200,
        "headers": {
            "X-Requested-With": "*",
            "Access-Control-Allow-Headers": "Content-Type,Authorization",
            "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else None,
            "Access-Control-Allow-Methods": allowlisted_methods,
        },

        'body': json.dumps(response)  # The response contains the presigned URL
    }