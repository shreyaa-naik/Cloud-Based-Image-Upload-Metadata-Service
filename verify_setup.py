"""
Verification script to check if LocalStack is set up correctly
"""
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

ENDPOINT_URL = 'http://localhost:4566'
REGION = 'us-east-1'
BUCKET_NAME = 'image-upload-bucket'
TABLE_NAME = 'image-metadata'

config = Config(region_name=REGION)

print("Verifying LocalStack setup...\n")

# Check S3
print("1. Checking S3 bucket...")
try:
    s3_client = boto3.client('s3', endpoint_url=ENDPOINT_URL, config=config)
    s3_client.head_bucket(Bucket=BUCKET_NAME)
    print(f"   ✓ S3 bucket '{BUCKET_NAME}' exists")
except ClientError as e:
    error_code = e.response['Error']['Code']
    if error_code == '404':
        print(f"   ✗ S3 bucket '{BUCKET_NAME}' not found")
        print(f"   Run: aws --endpoint-url={ENDPOINT_URL} s3 mb s3://{BUCKET_NAME} --region {REGION}")
    else:
        print(f"   ✗ Error checking S3: {e}")
except Exception as e:
    print(f"   ✗ Cannot connect to LocalStack. Is it running?")
    print(f"   Start with: docker-compose up -d")

# Check DynamoDB
print("\n2. Checking DynamoDB table...")
try:
    dynamodb = boto3.resource('dynamodb', endpoint_url=ENDPOINT_URL, config=config)
    table = dynamodb.Table(TABLE_NAME)
    table.load()
    print(f"   ✓ DynamoDB table '{TABLE_NAME}' exists")
except ClientError as e:
    error_code = e.response['Error']['Code']
    if error_code == 'ResourceNotFoundException':
        print(f"   ✗ DynamoDB table '{TABLE_NAME}' not found")
        print(f"   Run: aws --endpoint-url={ENDPOINT_URL} dynamodb create-table --table-name {TABLE_NAME} --attribute-definitions AttributeName=image_id,AttributeType=S --key-schema AttributeName=image_id,KeyType=HASH --billing-mode PAY_PER_REQUEST --region {REGION}")
    else:
        print(f"   ✗ Error checking DynamoDB: {e}")
except Exception as e:
    print(f"   ✗ Cannot connect to LocalStack. Is it running?")
    print(f"   Start with: docker-compose up -d")

print("\n" + "="*50)
print("If you see any ✗ errors, run: .\\setup_localstack.ps1")
print("="*50)


