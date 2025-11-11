import json
import boto3
import logging
import os

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handler(event, context):
    logger.info(f"Event received: {json.dumps(event)}")
    
    try:
        s3_client = boto3.client('s3')
        content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        expiration = 60
        bucket_name = os.environ["BUCKET_NAME"]
        logger.info(f"Bucket name: {bucket_name}")
        
        if not event.get('queryStringParameters') or not event['queryStringParameters'].get('fileName'):
            logger.error("Missing fileName parameter")
            raise ValueError("Missing fileName parameter")
            
        object_name = event['queryStringParameters']['fileName']
        logger.info(f"File name: {object_name}")

        # Restrict origin domains
        origin = event.get("headers", {}).get("origin")
        allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
        allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]
        logger.info(f"Origin: {origin}, Allowed domains: {allowlisted_domains}")

        response = s3_client.generate_presigned_url('put_object',
                                                    Params={'Bucket': bucket_name,
                                                            'Key': 'excel_files/'+object_name,
                                                            'ContentType': content_type
                                                            },
                                                    ExpiresIn=expiration,
                                                    HttpMethod='PUT'
                                                    )
        logger.info(f"Generated presigned URL: {response}")

        return {
            'statusCode': 200,
            "headers": {
                "X-Requested-With": "*",
                "Access-Control-Allow-Headers": "Content-Type,Authorization",
                "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else "*",
                "Access-Control-Allow-Methods": allowlisted_methods,
            },
            'body': json.dumps(response)
        }
        
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type,Authorization",
                "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
            },
            'body': json.dumps({'error': str(e)})
        }