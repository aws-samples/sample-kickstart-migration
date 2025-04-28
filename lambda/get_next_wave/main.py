import json
import os
from boto3 import resource, client
from boto3.dynamodb.conditions import Key
import logging
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

MAX_SEARCH_LIMIT = 5

# Initialize boto3 clients/resources at the module level
dynamodb = resource('dynamodb')
ssm_client = client('ssm')

def handler(event, context):
    try:
        # Validate input
        if not event.get('pathParameters') or not event['pathParameters'].get('appId'):
            logger.error("Missing required parameter: appId")
            return build_response(400, {"error": "Missing required parameter: appId"})
        
        app_id = event['pathParameters']['appId']
        logger.info(f"Processing request for appId: {app_id}")

        # Look up app details in DynamoDB
        table = dynamodb.Table(os.environ["TABLE_NAME"])

        try:
            # Get wave capacity from SSM Parameter Store
            wave_capacity_param = ssm_client.get_parameter(Name=os.environ["WAVE_CAPACITY"])
            max_capacity = int(wave_capacity_param.get("Parameter", {}).get("Value", "0"))
            
            if max_capacity <= 0:
                logger.warning(f"Invalid max capacity value: {max_capacity}")
                max_capacity = 10  # Default fallback value
        except ClientError as e:
            logger.error(f"Error retrieving wave capacity parameter: {str(e)}")
            return build_response(500, {"error": "Failed to retrieve wave capacity"})

        # Restrict origin domains
        origin = event.get("headers", {}).get("origin")
        try:
            allowlisted_domains = json.loads(os.environ.get("ALLOWED_CORS_ORIGINS", "[]"))
        except json.JSONDecodeError:
            logger.error("Invalid ALLOWED_CORS_ORIGINS format")
            allowlisted_domains = []
            
        allowlisted_methods = os.environ.get("ALLOWED_CORS_METHODS", "GET,OPTIONS")

        try:
            # Get app details - fixed the Key syntax
            response = table.get_item(
                Key={
                    "appId": app_id  # Correct way to use get_item
                }
            )
            
            if 'Item' not in response:
                logger.error(f"App ID not found: {app_id}")
                return build_response(404, {"error": f"App ID not found: {app_id}"})
                
            app_item = response['Item']
            current_wave = app_item.get('waveNumber', '0')
            
            # Handle empty Servers field gracefully
            servers_str = app_item.get('Servers', '')
            server_count = len(servers_str.split(',')) if servers_str else 0

            logger.info(f"Current wave for {app_id}: {current_wave}")
            logger.info(f"Server count for {app_id}: {server_count}")

        except ClientError as e:
            logger.error(f"DynamoDB error retrieving app: {str(e)}")
            return build_response(500, {"error": "Failed to retrieve app details"})

        next_available_wave = -1
        available_server_count = -1
        alternate_wave = ''

        # Search through the next waves
        for next_wave in range(int(current_wave) + 1, int(current_wave) + MAX_SEARCH_LIMIT):
            logger.info(f'Checking next wave: {next_wave}')
            
            try:
                # Query the next wave and find how many slots are available
                response = table.query(
                    IndexName='WaveNumberIndex',
                    KeyConditionExpression=Key('waveNumber').eq(str(next_wave))
                )

                apps_in_wave = response.get('Items', [])

                if not apps_in_wave:
                    logger.info("No more waves available")
                    break

                logger.info(f"Apps in wave: {len(apps_in_wave)}")

                # Calculate server count in wave more efficiently
                server_count_in_wave = sum(
                    len(app.get('Servers', '').split(',')) if app.get('Servers') else 0 
                    for app in apps_in_wave
                )

                # Check if there's enough capacity
                if max_capacity - server_count_in_wave > server_count:
                    logger.info(f"There is capacity in wave: {next_wave}")
                    next_available_wave = next_wave
                    available_server_count = max_capacity - server_count_in_wave
                    # Safely access migrationWave
                    alternate_wave = apps_in_wave[0].get('migrationWave', '') if apps_in_wave else ''
                    break
                
            except ClientError as e:
                logger.error(f"Error querying wave {next_wave}: {str(e)}")
                continue

        response_body = {
            'app_id': app_id,
            'current_wave': str(current_wave),
            'server_count': str(server_count),
            'next_available_wave': str(next_available_wave),
            'available_server_count': str(available_server_count),
            'alternate_wave': alternate_wave
        }

        return build_response(200, response_body, origin, allowlisted_domains, allowlisted_methods)
        
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return build_response(500, {"error": "Internal server error"})

def build_response(status_code, body, origin=None, allowlisted_domains=None, allowlisted_methods=None):
    """Helper function to build consistent API responses"""
    headers = {
        "Content-Type": "application/json",
        "X-Requested-With": "*",
        "Access-Control-Allow-Headers": "Content-Type,Authorization"
    }
    
    # Add CORS headers if origin is provided
    if origin and allowlisted_domains and origin in allowlisted_domains:
        headers["Access-Control-Allow-Origin"] = origin
    
    if allowlisted_methods:
        headers["Access-Control-Allow-Methods"] = allowlisted_methods
        
    return {
        'statusCode': status_code,
        'headers': headers,
        'body': json.dumps(body)
    }