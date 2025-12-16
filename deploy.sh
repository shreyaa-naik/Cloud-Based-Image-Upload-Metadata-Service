#!/bin/bash

# Deployment script for AWS Lambda
# Make sure AWS CLI is configured with proper credentials

FUNCTION_NAME="image-upload-service"
REGION="us-east-1"
ROLE_ARN="${LAMBDA_ROLE_ARN:-arn:aws:iam::123456789012:role/lambda-execution-role}"

echo "Deploying Lambda function..."

# Create deployment package
zip -r function.zip lambda_function.py

# Create or update Lambda function
aws lambda create-function \
    --function-name $FUNCTION_NAME \
    --runtime python3.9 \
    --role $ROLE_ARN \
    --handler lambda_function.lambda_handler \
    --zip-file fileb://function.zip \
    --environment Variables="{S3_BUCKET=image-upload-bucket,DYNAMODB_TABLE=image-metadata}" \
    --region $REGION \
    || aws lambda update-function-code \
        --function-name $FUNCTION_NAME \
        --zip-file fileb://function.zip \
        --region $REGION

echo "Deployment complete!"


