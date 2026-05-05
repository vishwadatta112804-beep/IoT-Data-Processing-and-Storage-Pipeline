import json
import boto3
from decimal import Decimal
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')

table = dynamodb.Table('iot_telemetry')
BUCKET_NAME = 'iot-telemetry-archive-vishwa'   # <-- change this

def lambda_handler(event, context):

    print("Event:", event)

    try:
        # Extract data
        topic = event.get('topic', 'devices/unknown')
        device_id = topic.split('/')[1]

        temperature = Decimal(str(event.get("value", 0)))

        timestamp = datetime.utcnow().isoformat()

        item = {
            "device_id": device_id,
            "timestamp": timestamp,
            "temperature_c": temperature,
            "temperature_f": Decimal(str((float(temperature) * 9/5) + 32)),
            "unit": "Celsius"
        }

        # Save to DynamoDB
        table.put_item(Item=item)

        # Save to S3
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=f"{device_id}/{timestamp}.json",
            Body=json.dumps(item, default=str)
        )

        print("SUCCESS: Stored in DB + S3")

    except Exception as e:
        print("ERROR:", str(e))

    return {
        "statusCode": 200
    }