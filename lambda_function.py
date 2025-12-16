import json
import os
import uuid
from datetime import datetime
from decimal import Decimal
import boto3
from botocore.exceptions import ClientError

# Initialize AWS clients
s3_client = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')

# Environment variables
S3_BUCKET = os.environ.get('S3_BUCKET', 'image-upload-bucket')
DYNAMODB_TABLE = os.environ.get('DYNAMODB_TABLE', 'image-metadata')
PRESIGNED_URL_EXPIRATION = int(os.environ.get('PRESIGNED_URL_EXPIRATION', 3600))

# Get DynamoDB table
table = dynamodb.Table(DYNAMODB_TABLE)


def decimal_default(obj):
    """Convert Decimal to float for JSON serialization"""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError


def create_response(status_code, body):
    """Create API Gateway response"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type'
        },
        'body': json.dumps(body, default=decimal_default)
    }


def upload_image(event):
    """Handle POST /images/upload - Generate presigned URL and save metadata"""
    try:
        body = json.loads(event.get('body', '{}'))
        user_id = body.get('user_id')
        content_type = body.get('content_type', 'image/jpeg')
        tags = body.get('tags', [])
        description = body.get('description', '')
        
        if not user_id:
            return create_response(400, {'error': 'user_id is required'})
        
        # Generate unique image ID and S3 key
        image_id = str(uuid.uuid4())
        s3_key = f"images/{user_id}/{image_id}"
        
        # Generate presigned URL for upload
        presigned_url = s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': S3_BUCKET,
                'Key': s3_key,
                'ContentType': content_type
            },
            ExpiresIn=PRESIGNED_URL_EXPIRATION
        )
        
        # Save metadata to DynamoDB
        metadata = {
            'image_id': image_id,
            'user_id': user_id,
            's3_key': s3_key,
            'content_type': content_type,
            'upload_time': Decimal(str(int(datetime.utcnow().timestamp()))),
            'tags': tags,
            'description': description
        }
        
        table.put_item(Item=metadata)
        
        return create_response(200, {
            'image_id': image_id,
            'presigned_url': presigned_url,
            'expires_in': PRESIGNED_URL_EXPIRATION
        })
        
    except Exception as e:
        return create_response(500, {'error': str(e)})


def list_images(event):
    """Handle GET /images - List images with filters"""
    try:
        query_params = event.get('queryStringParameters') or {}
        user_id = query_params.get('user_id')
        tag = query_params.get('tag')
        start_date = query_params.get('start_date')
        end_date = query_params.get('end_date')
        
        # Build filter expression
        filter_expressions = []
        expression_attribute_values = {}
        expression_attribute_names = {}
        
        if user_id:
            filter_expressions.append('#user_id = :user_id')
            expression_attribute_names['#user_id'] = 'user_id'
            expression_attribute_values[':user_id'] = user_id
        
        if tag:
            filter_expressions.append('contains(tags, :tag)')
            expression_attribute_values[':tag'] = tag
        
        if start_date:
            filter_expressions.append('upload_time >= :start_date')
            expression_attribute_values[':start_date'] = Decimal(str(int(start_date)))
        
        if end_date:
            filter_expressions.append('upload_time <= :end_date')
            expression_attribute_values[':end_date'] = Decimal(str(int(end_date)))
        
        # Scan table with filters
        scan_kwargs = {}
        if filter_expressions:
            scan_kwargs['FilterExpression'] = ' AND '.join(filter_expressions)
        if expression_attribute_values:
            scan_kwargs['ExpressionAttributeValues'] = expression_attribute_values
        if expression_attribute_names:
            scan_kwargs['ExpressionAttributeNames'] = expression_attribute_names
        
        response = table.scan(**scan_kwargs)
        items = response.get('Items', [])
        
        # Convert Decimal to int for upload_time
        for item in items:
            if 'upload_time' in item:
                item['upload_time'] = int(item['upload_time'])
        
        return create_response(200, {'images': items, 'count': len(items)})
        
    except Exception as e:
        return create_response(500, {'error': str(e)})


def download_image(event):
    """Handle GET /images/{id}/download - Return presigned URL for download"""
    try:
        image_id = event.get('pathParameters', {}).get('id')
        
        if not image_id:
            return create_response(400, {'error': 'image_id is required'})
        
        # Get metadata from DynamoDB
        response = table.get_item(Key={'image_id': image_id})
        
        if 'Item' not in response:
            return create_response(404, {'error': 'Image not found'})
        
        item = response['Item']
        s3_key = item['s3_key']
        
        # Generate presigned URL for download
        presigned_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': S3_BUCKET, 'Key': s3_key},
            ExpiresIn=PRESIGNED_URL_EXPIRATION
        )
        
        # Convert Decimal to int for upload_time
        if 'upload_time' in item:
            item['upload_time'] = int(item['upload_time'])
        
        return create_response(200, {
            'image_id': image_id,
            'presigned_url': presigned_url,
            'metadata': item,
            'expires_in': PRESIGNED_URL_EXPIRATION
        })
        
    except Exception as e:
        return create_response(500, {'error': str(e)})


def delete_image(event):
    """Handle DELETE /images/{id} - Delete image and metadata"""
    try:
        image_id = event.get('pathParameters', {}).get('id')
        
        if not image_id:
            return create_response(400, {'error': 'image_id is required'})
        
        # Get metadata from DynamoDB to find S3 key
        response = table.get_item(Key={'image_id': image_id})
        
        if 'Item' not in response:
            return create_response(404, {'error': 'Image not found'})
        
        s3_key = response['Item']['s3_key']
        
        # Delete from S3
        try:
            s3_client.delete_object(Bucket=S3_BUCKET, Key=s3_key)
        except ClientError as e:
            # Continue even if S3 delete fails (idempotency)
            pass
        
        # Delete from DynamoDB
        table.delete_item(Key={'image_id': image_id})
        
        return create_response(200, {'message': 'Image deleted successfully', 'image_id': image_id})
        
    except Exception as e:
        return create_response(500, {'error': str(e)})


def lambda_handler(event, context):
    """Main Lambda handler - routes requests to appropriate functions"""
    http_method = event.get('httpMethod', '')
    path = event.get('path', '')
    
    # Handle OPTIONS for CORS
    if http_method == 'OPTIONS':
        return create_response(200, {})
    
    # Route requests
    if http_method == 'POST' and path == '/images/upload':
        return upload_image(event)
    elif http_method == 'GET' and path == '/images':
        return list_images(event)
    elif http_method == 'GET' and '/download' in path:
        # Extract image_id from path like /images/{id}/download
        path_parts = path.split('/')
        if len(path_parts) >= 3 and path_parts[-1] == 'download':
            image_id = path_parts[-2]
            event['pathParameters'] = {'id': image_id}
            return download_image(event)
        return create_response(400, {'error': 'Invalid path format'})
    elif http_method == 'DELETE' and path.startswith('/images/'):
        # Extract image_id from path like /images/{id}
        path_parts = path.split('/')
        if len(path_parts) >= 3:
            image_id = path_parts[-1]
            event['pathParameters'] = {'id': image_id}
            return delete_image(event)
        return create_response(400, {'error': 'Invalid path format'})
    else:
        return create_response(404, {'error': 'Not found'})

