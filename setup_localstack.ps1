# PowerShell script for Windows to setup LocalStack
# This script creates S3 bucket and DynamoDB table in LocalStack

$ENDPOINT_URL = "http://localhost:4566"
$REGION = "us-east-1"
$BUCKET_NAME = "image-upload-bucket"
$TABLE_NAME = "image-metadata"

Write-Host "Setting up LocalStack resources..." -ForegroundColor Green

# Create S3 bucket
Write-Host "Creating S3 bucket..." -ForegroundColor Yellow
aws --endpoint-url=$ENDPOINT_URL s3 mb s3://$BUCKET_NAME --region $REGION 2>$null

# Configure S3 CORS for presigned uploads from the browser
Write-Host "Configuring S3 CORS..." -ForegroundColor Yellow
$cors = @'
{
  "CORSRules": [
    {
      "AllowedHeaders": ["*"],
      "AllowedMethods": ["GET", "PUT", "DELETE"],
      "AllowedOrigins": ["*"],
      "ExposeHeaders": ["ETag"],
      "MaxAgeSeconds": 3000
    }
  ]
}
'@
aws --endpoint-url=$ENDPOINT_URL s3api put-bucket-cors --bucket $BUCKET_NAME --cors-configuration "$cors" --region $REGION

# Create DynamoDB table
Write-Host "Creating DynamoDB table..." -ForegroundColor Yellow
aws --endpoint-url=$ENDPOINT_URL dynamodb create-table `
    --table-name $TABLE_NAME `
    --attribute-definitions AttributeName=image_id,AttributeType=S `
    --key-schema AttributeName=image_id,KeyType=HASH `
    --billing-mode PAY_PER_REQUEST `
    --region $REGION

Write-Host "Setup complete!" -ForegroundColor Green
Write-Host "S3 Bucket: $BUCKET_NAME" -ForegroundColor Cyan
Write-Host "DynamoDB Table: $TABLE_NAME" -ForegroundColor Cyan

