#!/bin/bash

# Setup script for LocalStack
# This script creates S3 bucket and DynamoDB table in LocalStack

ENDPOINT_URL="http://localhost:4566"
REGION="us-east-1"
BUCKET_NAME="image-upload-bucket"
TABLE_NAME="image-metadata"

echo "Setting up LocalStack resources..."

# Create S3 bucket
echo "Creating S3 bucket..."
aws --endpoint-url=$ENDPOINT_URL s3 mb s3://$BUCKET_NAME --region $REGION 2>/dev/null || true

# Configure S3 CORS for browser uploads
echo "Configuring S3 CORS..."
aws --endpoint-url=$ENDPOINT_URL s3api put-bucket-cors --bucket $BUCKET_NAME --cors-configuration '{
  "CORSRules": [
    {
      "AllowedHeaders": ["*"],
      "AllowedMethods": ["GET", "PUT", "DELETE"],
      "AllowedOrigins": ["*"],
      "ExposeHeaders": ["ETag"],
      "MaxAgeSeconds": 3000
    }
  ]
}' --region $REGION

# Create DynamoDB table
echo "Creating DynamoDB table..."
aws --endpoint-url=$ENDPOINT_URL dynamodb create-table \
    --table-name $TABLE_NAME \
    --attribute-definitions AttributeName=image_id,AttributeType=S \
    --key-schema AttributeName=image_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region $REGION

echo "Setup complete!"
echo "S3 Bucket: $BUCKET_NAME"
echo "DynamoDB Table: $TABLE_NAME"

