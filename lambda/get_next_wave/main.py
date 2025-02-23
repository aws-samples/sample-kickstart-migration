import json
import os
import boto3
from boto3.dynamodb.conditions import Key
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

MAX_SEARCH_LIMIT = 5


def handler(event, context):

    app_id = event['pathParameters']['appId']
    logger.info("Finding next wave for App ID: " + app_id)

    # Look up app details in DynamoDB
    client = boto3.resource('dynamodb')
    table = client.Table(os.environ["TABLE_NAME"])

    ssm_client = boto3.client('ssm')
    wave_capacity_param = ssm_client.get_parameter(Name=os.environ["WAVE_CAPACITY"])
    max_capacity = wave_capacity_param.get("Parameter").get("Value")

    # Restrict origin domains
    origin = event.get("headers", {}).get("origin")
    allowlisted_domains = json.loads(os.environ["ALLOWED_CORS_ORIGINS"])
    allowlisted_methods = os.environ["ALLOWED_CORS_METHODS"]

    response = table.get_item(Key={
        "appId": app_id,
    })

    current_wave = response['Item']['waveNumber']
    server_count = len(response['Item']['Servers'].split(','))

    logger.info("Current wave for " + app_id + ": " + current_wave)
    logger.info("Server count for " + app_id + ": " + str(server_count))

    next_wave = int(current_wave) + 1
    next_available_wave = -1
    available_server_count = -1
    alternate_wave = ''

    # Search through the next waves until the MAX_SEARCH_LIMIT defined because we don't want to loop forever.
    # This may change in the future.
    while next_wave - int(current_wave) < MAX_SEARCH_LIMIT:
        logger.info('checking next wave: ' + str(next_wave))
        # query the next wave and find how many slots are available
        response = table.query(
            IndexName='WaveNumberIndex',
            KeyConditionExpression=Key('waveNumber').eq(str(next_wave))
        )

        apps_in_wave = response['Items']

        if len(apps_in_wave) == 0:
            logger.info("No more waves available")
            break

        logger.info("Apps in wave: " + str(len(apps_in_wave)))

        server_count_in_wave = 0
        for index in range(len(apps_in_wave)):
            # add server count
            server_count_in_wave = server_count_in_wave + len(apps_in_wave[index]['Servers'].split(','))

        if int(max_capacity) - server_count_in_wave > server_count:
            logger.info("There is capacity in wave: " + str(next_wave))
            next_available_wave = next_wave
            available_server_count = int(max_capacity) - server_count_in_wave
            alternate_wave = apps_in_wave[0]['migrationWave']
            break
        else:
            # check next wave
            next_wave = next_wave + 1
            continue

    response_body = {
        'app_id': app_id,
        'current_wave': str(current_wave),
        'server_count': str(server_count),
        'next_available_wave': str(next_available_wave),
        'available_server_count': str(available_server_count),
        'alternate_wave': alternate_wave
    }

    return {
        'statusCode': 200,
        "headers": {
            "X-Requested-With": "*",
            "Access-Control-Allow-Headers": "Content-Type,Authorization",
            "Access-Control-Allow-Origin": origin if origin in allowlisted_domains else None,
            "Access-Control-Allow-Methods": allowlisted_methods,
        },
        'body': json.dumps(response_body)
    }