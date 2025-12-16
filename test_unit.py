import pytest
import json
import boto3
from moto import mock_s3, mock_dynamodb
from decimal import Decimal
from lambda_function import lambda_handler, S3_BUCKET, DYNAMODB_TABLE


@pytest.fixture
def setup_aws_resources():
    """Setup S3 bucket and DynamoDB table for testing"""
    with mock_s3(), mock_dynamodb():
        # Create S3 bucket
        s3_client = boto3.client('s3', region_name='us-east-1')
        s3_client.create_bucket(Bucket=S3_BUCKET)
        
        # Create DynamoDB table
        dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
        table = dynamodb.create_table(
            TableName=DYNAMODB_TABLE,
            KeySchema=[
                {'AttributeName': 'image_id', 'KeyType': 'HASH'}
            ],
            AttributeDefinitions=[
                {'AttributeName': 'image_id', 'AttributeType': 'S'}
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        
        yield


def test_upload_image_success(setup_aws_resources):
    """Test successful image upload"""
    event = {
        'httpMethod': 'POST',
        'path': '/images/upload',
        'body': json.dumps({
            'user_id': 'user123',
            'content_type': 'image/jpeg',
            'tags': ['nature', 'landscape'],
            'description': 'Beautiful landscape'
        })
    }
    
    response = lambda_handler(event, None)
    assert response['statusCode'] == 200
    
    body = json.loads(response['body'])
    assert 'image_id' in body
    assert 'presigned_url' in body
    assert 'expires_in' in body


def test_upload_image_missing_user_id(setup_aws_resources):
    """Test upload without user_id"""
    event = {
        'httpMethod': 'POST',
        'path': '/images/upload',
        'body': json.dumps({
            'content_type': 'image/jpeg'
        })
    }
    
    response = lambda_handler(event, None)
    assert response['statusCode'] == 400
    
    body = json.loads(response['body'])
    assert 'error' in body


def test_list_images_empty(setup_aws_resources):
    """Test listing images when table is empty"""
    event = {
        'httpMethod': 'GET',
        'path': '/images',
        'queryStringParameters': None
    }
    
    response = lambda_handler(event, None)
    assert response['statusCode'] == 200
    
    body = json.loads(response['body'])
    assert body['count'] == 0
    assert body['images'] == []


def test_list_images_with_filters(setup_aws_resources):
    """Test listing images with filters"""
    # First upload an image
    upload_event = {
        'httpMethod': 'POST',
        'path': '/images/upload',
        'body': json.dumps({
            'user_id': 'user123',
            'tags': ['nature'],
            'description': 'Test image'
        })
    }
    upload_response = lambda_handler(upload_event, None)
    upload_body = json.loads(upload_response['body'])
    image_id = upload_body['image_id']
    
    # List with user_id filter
    list_event = {
        'httpMethod': 'GET',
        'path': '/images',
        'queryStringParameters': {'user_id': 'user123'}
    }
    
    response = lambda_handler(list_event, None)
    assert response['statusCode'] == 200
    
    body = json.loads(response['body'])
    assert body['count'] >= 1


def test_download_image_success(setup_aws_resources):
    """Test successful image download"""
    # First upload an image
    upload_event = {
        'httpMethod': 'POST',
        'path': '/images/upload',
        'body': json.dumps({
            'user_id': 'user123',
            'content_type': 'image/jpeg'
        })
    }
    upload_response = lambda_handler(upload_event, None)
    upload_body = json.loads(upload_response['body'])
    image_id = upload_body['image_id']
    
    # Download the image
    download_event = {
        'httpMethod': 'GET',
        'path': f'/images/{image_id}/download',
        'pathParameters': {'id': image_id}
    }
    
    response = lambda_handler(download_event, None)
    assert response['statusCode'] == 200
    
    body = json.loads(response['body'])
    assert 'presigned_url' in body
    assert body['image_id'] == image_id


def test_download_image_not_found(setup_aws_resources):
    """Test downloading non-existent image"""
    event = {
        'httpMethod': 'GET',
        'path': '/images/nonexistent/download',
        'pathParameters': {'id': 'nonexistent'}
    }
    
    response = lambda_handler(event, None)
    assert response['statusCode'] == 404
    
    body = json.loads(response['body'])
    assert 'error' in body


def test_delete_image_success(setup_aws_resources):
    """Test successful image deletion"""
    # First upload an image
    upload_event = {
        'httpMethod': 'POST',
        'path': '/images/upload',
        'body': json.dumps({
            'user_id': 'user123',
            'content_type': 'image/jpeg'
        })
    }
    upload_response = lambda_handler(upload_event, None)
    upload_body = json.loads(upload_response['body'])
    image_id = upload_body['image_id']
    
    # Delete the image
    delete_event = {
        'httpMethod': 'DELETE',
        'path': f'/images/{image_id}',
        'pathParameters': {'id': image_id}
    }
    
    response = lambda_handler(delete_event, None)
    assert response['statusCode'] == 200
    
    body = json.loads(response['body'])
    assert body['message'] == 'Image deleted successfully'


def test_delete_image_not_found(setup_aws_resources):
    """Test deleting non-existent image"""
    event = {
        'httpMethod': 'DELETE',
        'path': '/images/nonexistent',
        'pathParameters': {'id': 'nonexistent'}
    }
    
    response = lambda_handler(event, None)
    assert response['statusCode'] == 404
    
    body = json.loads(response['body'])
    assert 'error' in body


def test_invalid_endpoint(setup_aws_resources):
    """Test invalid endpoint"""
    event = {
        'httpMethod': 'GET',
        'path': '/invalid',
        'queryStringParameters': None
    }
    
    response = lambda_handler(event, None)
    assert response['statusCode'] == 404


def test_cors_options(setup_aws_resources):
    """Test CORS OPTIONS request"""
    event = {
        'httpMethod': 'OPTIONS',
        'path': '/images/upload'
    }
    
    response = lambda_handler(event, None)
    assert response['statusCode'] == 200
    assert 'Access-Control-Allow-Origin' in response['headers']


