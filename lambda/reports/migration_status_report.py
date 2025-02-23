import boto3
import logging
import os
import io
import awswrangler as wr

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ddb_resource = boto3.resource("dynamodb")
s3_resource = boto3.resource('s3')

def scanTable(tableName):
        table = ddb_resource.Table(tableName)
        scan_response = table.scan()
        return scan_response

def handler(event, context):
    try:
        df = wr.dynamodb.read_items(table_name=os.environ["TABLE_NAME"], allow_full_scan=True)
        csv_buffer = io.StringIO()
        columns = ["appId", "appName", "appOwner", "appOwnerEmail", "Manager", "managerEmail", "migrationStatus", "migrationWave", "accountNumber", "acceptAppDowntime", "declineReason", "Environment", "Servers"] #Update columns names for report as your requirements
        df.to_csv(csv_buffer, index=False, columns=columns)
        s3_resource.Object(os.environ["BUCKET_NAME"], f"reports/Migration-Status-Report.csv").put(Body=csv_buffer.getvalue())
    except Exception as e:
        logger.error(e)