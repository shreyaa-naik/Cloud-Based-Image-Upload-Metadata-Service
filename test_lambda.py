"""
Simple test script to test Lambda function locally
Make sure LocalStack is running and resources are set up
"""
import json
import os
import boto3
from lambda_function import lambda_handler

# Set environment variables for local testing
os.environ['S3_BUCKET'] = 'image-upload-bucket'
os.environ['DYNAMODB_TABLE'] = 'image-metadata'

# Configure boto3 to use LocalStack
os.environ['AWS_ACCESS_KEY_ID'] = 'test'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'test'
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

# Point boto3 to LocalStack
from botocore.config import Config

config = Config(
    region_name='us-east-1'
)

# Reinitialize clients with LocalStack endpoint
import lambda_function
lambda_function.s3_client = boto3.client('s3', endpoint_url='http://localhost:4566', config=config)
lambda_function.dynamodb = boto3.resource('dynamodb', endpoint_url='http://localhost:4566', config=config)
lambda_function.table = lambda_function.dynamodb.Table('image-metadata')


def test_upload():
    """Test image upload"""
    print("\n=== Testing Image Upload ===")
    event = {
        'httpMethod': 'POST',
        'path': '/images/upload',
        'body': json.dumps({
            'user_id': 'user123',
            'content_type': 'image/jpeg',
            'tags': ['test', 'demo'],
            'description': 'Test image upload'
        })
    }
    
    response = lambda_handler(event, None)
    print(f"Status Code: {response['statusCode']}")
    body = json.loads(response['body'])
    print(f"Response: {json.dumps(body, indent=2)}")
    return body.get('image_id') if response['statusCode'] == 200 else None


def test_list():
    """Test listing images"""
    print("\n=== Testing List Images ===")
    event = {
        'httpMethod': 'GET',
        'path': '/images',
        'queryStringParameters': {'user_id': 'user123'}
    }
    
    response = lambda_handler(event, None)
    print(f"Status Code: {response['statusCode']}")
    body = json.loads(response['body'])
    print(f"Response: {json.dumps(body, indent=2)}")


def test_download(image_id):
    """Test image download"""
    if not image_id:
        print("\n=== Skipping Download Test (no image_id) ===")
        return
    
    print(f"\n=== Testing Image Download (ID: {image_id}) ===")
    event = {
        'httpMethod': 'GET',
        'path': f'/images/{image_id}/download',
        'pathParameters': {'id': image_id}
    }
    
    response = lambda_handler(event, None)
    print(f"Status Code: {response['statusCode']}")
    body = json.loads(response['body'])
    print(f"Response: {json.dumps(body, indent=2)}")


def test_delete(image_id):
    """Test image deletion"""
    if not image_id:
        print("\n=== Skipping Delete Test (no image_id) ===")
        return
    
    print(f"\n=== Testing Image Delete (ID: {image_id}) ===")
    event = {
        'httpMethod': 'DELETE',
        'path': f'/images/{image_id}',
        'pathParameters': {'id': image_id}
    }
    
    response = lambda_handler(event, None)
    print(f"Status Code: {response['statusCode']}")
    body = json.loads(response['body'])
    print(f"Response: {json.dumps(body, indent=2)}")


if __name__ == '__main__':
    print("Starting Lambda Function Tests...")
    print("Make sure LocalStack is running on http://localhost:4566")
    
    # Run tests
    image_id = test_upload()
    test_list()
    test_download(image_id)
    test_delete(image_id)
    
    print("\n=== Tests Complete ===")

