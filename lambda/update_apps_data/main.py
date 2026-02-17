import boto3
import os
import json
import logging
import base64
import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ses_client = boto3.client('ses')

def handler(event, context):
    if event['isBase64Encoded'] == True:
        event['body'] = base64.b64decode(event['body'])
        event['isBase64Encoded'] = False

    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]

    # Return payload
    payload = {
                "statusCode": 400,
                "headers": {
                    "X-Requested-With": "*",
                    "Access-Control-Allow-Headers": "Content-Type,Authorization",
                    "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else allowlisted_domains[0] if allowlisted_domains else "*",
                    "Access-Control-Allow-Methods": allowlisted_methods,
                },
                "body": 'No body provided'
            }
    
    if event["body"] is not None:
        
        item = json.loads(event["body"])
        client = boto3.resource("dynamodb")
        table = client.Table(os.environ["TABLE_NAME"])

        logger.info(event["pathParameters"])
        app_id = event["pathParameters"]["appId"]
        
        exp_values, exp_update, exp_names = get_update_expressions(item)
        response = table.update_item(
            Key={
                "appId": app_id
            },
            UpdateExpression = exp_update,
            ExpressionAttributeNames= exp_names,
            ExpressionAttributeValues= exp_values,
            ReturnValues="UPDATED_NEW"
        )
        payload["statusCode"] = 200
        payload["body"] = json.dumps(response)
        if 'migrationStatus' in item:
            if "Accepted" in item.get("migrationStatus"):
                ccAddress = ""
                subject = "Migration to AWS for your application is scheduled."
                msg = (
                    f'Dear {item.get("appOwner")}, Thank you for accepting the migration to AWS for your application {item.get("appName")}.' 
                    f' The application has been scheduled to be migrated in {item.get("migrationWave")}.'
                    f' The migration team will be in touch with further updates. If you have any questions, please don\'t hesitate to reach out to the migration team.'
                    )
                email = item.get("appOwnerEmail")
                send_email(email, ccAddress, subject, msg)
            elif "Declined" in item.get("migrationStatus"):
                subject = "Migration to AWS for your application is declined."
                msg = (
                    f'Dear {item.get("appOwner")}, This is to confirm that you have chosen to decline the migration of your application, {item.get("appName")}, to AWS.'
                    f' This application was originally scheduled to be migrated in {item.get("migrationWave")}.'
                    f' Decline reason -- {item.get("declineReason")}'
                    f' If you need further assistance or have any questions, please don\'t hesitate to reach out to the migration team.'
                    )
                
                email = item.get("appOwnerEmail")
                ccAddress = item.get("managerEmail")
                send_email_response = send_email(email, ccAddress, subject, msg)
                logger.info(send_email_response)

        payload["statusCode"] = 200
        payload["body"] = json.dumps(response)

    return payload


# Get update expressions.
def get_update_expressions(json):
    exp_update = "SET"
    exp_values = {}
    exp_names = {}
    # Iterate through each key in the payload
    for key in json:
        value = json[key]
        exp_update += " #" + key + "=:" + key + ","
        exp_names["#"+key] = key
        exp_values[":"+key] = value

    # Remove the trailing comma
    exp_update = exp_update[:-1]
    # return all 3 expressions
    return exp_values, exp_update, exp_names


def send_email(toAddress, ccAddress, subject, message):
    if ccAddress:
        logger.info(f'Sending email to {toAddress} and {ccAddress}')
        destination = {
            'ToAddresses': [toAddress],
            'CcAddresses': [ccAddress]
        }
    else:
        logger.info(f'Sending email to {toAddress}')
        destination = { 'ToAddresses': [toAddress] }
    try:
        response = ses_client.send_email(
            Destination = destination,
            Message = {
                'Body': {
                    'Text': {
                        'Charset': 'UTF-8',
                        'Data': message,
                    },
                },
                'Subject': {
                    'Charset': 'UTF-8',
                    'Data': subject,
                },
            },
            Source = os.environ.get('SENDER_EMAIL', 'admin@company.com'),
        )
        return response
    except Exception as e:
        logger.info(e)