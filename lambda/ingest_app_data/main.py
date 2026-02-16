import boto3
import pandas as pd
import datetime as dt
import pytz
from io import StringIO, BytesIO
import logging
import os
import json
import csv
import re

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3_client = boto3.client("s3")
dynamodb_client = boto3.resource("dynamodb")

def validate_file_content(file_content, file_size):
    """Validate file size and scan for malicious patterns"""
    
    # File size validation (10MB)
    MAX_FILE_SIZE = 10 * 1024 * 1024
    if file_size > MAX_FILE_SIZE:
        raise ValueError(f"File size {file_size} exceeds maximum allowed size of {MAX_FILE_SIZE} bytes")
    
    # Malicious pattern detection
    malicious_patterns = [
        rb'<script[^>]*>.*?</script>',  # Script tags
        rb'javascript:',               # JavaScript URLs
        rb'vbscript:',                # VBScript URLs
        rb'data:text/html',           # Data URLs with HTML
        rb'=cmd|',                    # Excel formula injection
        rb'=system\(',                # System calls
        rb'powershell',               # PowerShell commands
        rb'cmd\.exe',                 # Command execution
    ]
    
    for pattern in malicious_patterns:
        if re.search(pattern, file_content, re.IGNORECASE):
            raise ValueError("Potentially malicious content detected in file")
    
    return True

# Read excel file preprocessing data business logic
def preprocess_excel_into_dataframe(file_content):
    try:
        mergedSheet = pd.DataFrame()
        xls = pd.ExcelFile(BytesIO(file_content))    # read excel object from bytes
        sheet = pd.read_excel(xls)
        return sheet
        
    except FileNotFoundError:
        logger.error("File not found.")
        return

def handler(event, context):
    logger.info('## EVENT')
    logger.info(json.dumps(event))
    bucket_name = event['Records'][0]['s3']['bucket']['name']
    s3_file_name = event['Records'][0]['s3']['object']['key']

    try:
        # (i) Retrieve uploaded excel file from s3 folder
        resp = s3_client.get_object(Bucket=bucket_name,Key=s3_file_name)
        file_content = resp['Body'].read()
        file_size = resp['ContentLength']
        
        # Validate file before processing
        validate_file_content(file_content, file_size)
        logger.info("File validation passed")

        # (ii) Preprocess all requested sheets into panda dataframes
        all_sheet_dataframes = preprocess_excel_into_dataframe(file_content)
        logger.info("Done aggregating output")
        
        csv_buffer = StringIO()
        logger.info("Created csv buffer")

        # (iii) Combine all dataframes into one large csv with sorted columns
        local = pytz.timezone("America/New_York")
        dt_string = dt.datetime.now(local).strftime("%Y-%m-%d_")
        all_sheet_dataframes[sorted(all_sheet_dataframes, key=lambda v: v.upper())].to_csv(csv_buffer, index=False)
        logger.info("Finished writing file to csv")
        
        # (iv) Save CSV output in s3 folder
        out_file_name = "csv_files/"+ dt_string + "migrationToolDB.csv"
        resp = s3_client.put_object(Body=csv_buffer.getvalue().rstrip(),Bucket=bucket_name, Key=out_file_name)
        logger.info("Saved output")

        # (v) Retrieve CSV file from s3 folder
        response = s3_client.list_objects(
            Bucket= bucket_name,
            Delimiter=",",
            Prefix= "csv_files/" + dt_string,
        )

        logger.info(response)

        # (vi) Write to dynamodb table
        if 'Contents' in response:
            s3_file_name = response['Contents'][0]['Key']
            logger.info("S3 CSV File: " + s3_file_name)

            resp = s3_client.get_object(Bucket=bucket_name, Key=s3_file_name)
            data = resp['Body'].read().decode("utf-8-sig")
            entries = data.split("\n")
            logger.info("Begin reading CSV")

            entry_headers = entries[0].rstrip().split(",")
            logger.info(entry_headers)

            csv_buffer = StringIO()
            logger.info("Created csv buffer")
            
            temp_csv_file = csv.writer(csv_buffer) 
            temp_csv_file.writerow(entry_headers)
            logger.info("Writing headers to CSV")

            for entry in entries[1:]:
                entry_data = entry.rstrip().split(",")
                new_entry = {}

                # Creating dictionary mapping of values to headers
                for header in entry_headers:
                    new_entry[header] = entry_data[entry_headers.index(header)].replace("|", ",")  # translate | to ,

                try:
                    table = dynamodb_client.Table(os.environ["TABLE_NAME"])
                    
                    # Retrieving isModified and isLocked flags for each entry
                    response = table.get_item(Key={
                        "appId": new_entry["appId"],
                    })
                    isModified = "false"
                    isLocked = "false"
                    
                    if "Item" in response:
                        json_resp = response["Item"] 
                        if "isModified" in json_resp:
                            isModified =  json_resp["isModified"]
                        if "isLocked" in json_resp:
                            isLocked = json_resp["isLocked"]
                    
                    # Determine whether to update entry or put in exceptions file
                    if isModified == "false" and isLocked == "false":
                        table.put_item(
                            TableName=os.environ["TABLE_NAME"],
                            Item=new_entry
                        )
                        logger.info(f"updated entry: {new_entry['appId']}")
                    else:
                        for keyId in new_entry.keys():
                            if new_entry[keyId] != json_resp[keyId]:
                                logger.info(f"unable to update: {new_entry['appId']}")
                                temp_csv_file.writerow(new_entry.values())
                                break

                except Exception as e:
                    logger.error(e)
                    break

            logger.info("Finished writing to csv")

            # (vii) Save CSV output to s3 folder
            file_name = s3_file_name.split('/')[1].split('_')
            dt_string = file_name[0] + "_" + file_name[1]       
            out_file_name = "csv_exceptions/"+ dt_string + "_migrationToolExceptions.csv"
            resp = s3_client.put_object(Body=csv_buffer.getvalue().rstrip(),Bucket=bucket_name, Key=out_file_name)

            logger.info("Saved output")

    except Exception as e:
        logger.error(e)