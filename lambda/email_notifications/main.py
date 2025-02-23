import os
import logging
import json
import boto3
from boto3.dynamodb.conditions import Key
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb_resource = boto3.resource('dynamodb')
dynamodb_client = boto3.client('dynamodb')
ses_client = boto3.client('ses')

def update_record(tableName, appId, updateString):
    update_response = dynamodb_client.update_item(
        TableName = tableName,
        Key={
            "appId": { "S": appId }
        },
        UpdateExpression = "set reminderEmailSent = :val",
        ExpressionAttributeValues= { ":val": { "S": updateString } },
    )
    return update_response

def get_apps(table_name, index_name, key, eqString):
    
    table = dynamodb_resource.Table(table_name)
    query_response = table.query(
        IndexName = index_name,
        KeyConditionExpression=Key(key).eq(str(eqString))
    )
    return query_response

def send_email(toAddress, subject, message):
    try:
        response = ses_client.send_email(
            Destination = {
                'ToAddresses': "gauvr@amazon.com",
                # 'ToAddresses': [toAddress],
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
            Source = 'gauvr@amazon.com',    #Change source to the proper address
        )
        return response
    except Exception as e:
        logger.info(e)

def handler(event, context):
    logger.info(f"Event is: {json.dumps(event)}")
    
    query_response = get_apps(os.environ["TABLE_NAME"], "MigrationStatusIndex", "migrationStatus", "Migration Not Accepted")
    for item in query_response["Items"]:
        logger.info(item)
        try:
            if item.get('migrationStatus') == 'Migration Not Accepted':
                update_response = update_record(os.environ["TABLE_NAME"], item.get("appId"), str(datetime.now().date()))
                logger.info(update_response)

                if update_response.get("ResponseMetadata").get("HTTPStatusCode") == 200:
                    msg = (f'''
                            <html>
                            <head></head>
                            <body>
                            Dear {item.get("appOwner")}, <br> \
                            This is a gentle reminder to review and accept the migration of your application, \
                            {item.get("appName")}, to AWS which is currently scheduled to be migrated in the \
                            {item.get("migrationWave")} migration wave. <br> \
                            Please visit the Migration Kickstart tool to review and accept the migration. <br> \
                            <br> \
                            If you have any questions or concerns, please feel free to reach out to us at any time. <br> \
                            <br> \
                            Regards, <br> \
                            <br> \
                            Thanks, <br> \
                            Migration Team <br> \
                            </body>
                            </html>
                            ''')
    
                    if not item.get("appOwnerEmail"):
                        logger.info("No email address found for application owner in DynamoDB. Cannot send an email.")
                    else:
                        logger.info(f'Sending reminder email.')
                        email_response = send_email(item.get("appOwnerEmail"), "Kickstart migration accept pending", msg)
                        logger.info(f'Message id is {email_response}.')
        except Exception as e:
            logger.info(e)