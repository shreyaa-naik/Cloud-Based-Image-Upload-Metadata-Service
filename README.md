# Cloud-Based Image Upload & Metadata Service

A scalable, cloud-native service for image upload, storage, and metadata management built with AWS Lambda, S3, and DynamoDB.

## Features

- **Image Upload**: Generate presigned S3 URLs for secure image uploads
- **Metadata Management**: Store and query image metadata in DynamoDB
- **Image Listing**: List images with filters (user_id, tag, date range)
- **Image Download**: Generate presigned URLs for secure image downloads
- **Image Deletion**: Remove images and their metadata

## Technology Stack

- **AWS Services**: API Gateway, Lambda, S3, DynamoDB
- **Language**: Python 3.7+
- **Local Development**: LocalStack
- **Testing**: pytest, moto

## Prerequisites for Windows 11

Before you begin, make sure you have the following installed:

1. **Python 3.7 or higher**
   - Download from [python.org](https://www.python.org/downloads/)
   - During installation, check "Add Python to PATH"

2. **Docker Desktop**
   - Download from [docker.com](https://www.docker.com/products/docker-desktop/)
   - Install and start Docker Desktop

3. **AWS CLI** (for LocalStack setup)
   - Download from [aws.amazon.com/cli](https://aws.amazon.com/cli/)
   - Or install using: `pip install awscli`

4. **Git** (optional, for version control)
   - Download from [git-scm.com](https://git-scm.com/download/win)

## Installation Steps for Windows 11

### Step 1: Open PowerShell

Press `Win + X` and select "Windows PowerShell" or "Terminal"

### Step 2: Navigate to Project Directory

```powershell
cd D:\realcloud
```

### Step 3: Create Virtual Environment

```powershell
python -m venv venv
```

### Step 4: Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 5: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 6: Start LocalStack with Docker

```powershell
docker-compose up -d
```

Wait for LocalStack to start (about 30 seconds). You can check if it's running:
```powershell
docker ps
```

### Step 7: Setup LocalStack Resources

Run the PowerShell setup script:
```powershell
.\setup_localstack.ps1
```

Or manually:
```powershell
aws --endpoint-url=http://localhost:4566 s3 mb s3://image-upload-bucket --region us-east-1
aws --endpoint-url=http://localhost:4566 dynamodb create-table --table-name image-metadata --attribute-definitions AttributeName=image_id,AttributeType=S --key-schema AttributeName=image_id,KeyType=HASH --billing-mode PAY_PER_REQUEST --region us-east-1
```

## Running the Service

### Option 1: Using LocalStack API Gateway (Recommended for Testing)

For a simple test, you can use the Lambda function directly with a test event. However, for full API Gateway integration, you'll need to deploy the Lambda to LocalStack.

### Option 2: Direct Lambda Testing

Create a test script `test_lambda.py`:

```python
import json
from lambda_function import lambda_handler

# Test upload
event = {
    'httpMethod': 'POST',
    'path': '/images/upload',
    'body': json.dumps({
        'user_id': 'user123',
        'content_type': 'image/jpeg',
        'tags': ['test'],
        'description': 'Test image'
    })
}

response = lambda_handler(event, None)
print(json.dumps(json.loads(response['body']), indent=2))
```

Run it:
```powershell
python test_lambda.py
```

## Testing

### Run Unit Tests

```powershell
pytest test_unit.py -v
```

### Run Integration Tests

Make sure LocalStack is running, then:
```powershell
pytest test_integration.py -v
```

## API Usage Examples

### 1. Upload Image

**Request:**
```powershell
$body = @{
    user_id = "user123"
    content_type = "image/jpeg"
    tags = @("nature", "landscape")
    description = "Beautiful landscape"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:4566/restapis/test/stage/_user_request_/images/upload" -Method Post -Body $body -ContentType "application/json"
```

**Response:**
```json
{
  "image_id": "550e8400-e29b-41d4-a716-446655440000",
  "presigned_url": "https://...",
  "expires_in": 3600
}
```

### 2. List Images

**Request:**
```powershell
Invoke-RestMethod -Uri "http://localhost:4566/restapis/test/stage/_user_request_/images?user_id=user123" -Method Get
```

**Response:**
```json
{
  "images": [
    {
      "image_id": "550e8400-e29b-41d4-a716-446655440000",
      "user_id": "user123",
      "s3_key": "images/user123/550e8400-e29b-41d4-a716-446655440000",
      "content_type": "image/jpeg",
      "upload_time": 1609459200,
      "tags": ["nature", "landscape"],
      "description": "Beautiful landscape"
    }
  ],
  "count": 1
}
```

### 3. Download Image

**Request:**
```powershell
Invoke-RestMethod -Uri "http://localhost:4566/restapis/test/stage/_user_request_/images/550e8400-e29b-41d4-a716-446655440000/download" -Method Get
```

**Response:**
```json
{
  "image_id": "550e8400-e29b-41d4-a716-446655440000",
  "presigned_url": "https://...",
  "metadata": {...},
  "expires_in": 3600
}
```

### 4. Delete Image

**Request:**
```powershell
Invoke-RestMethod -Uri "http://localhost:4566/restapis/test/stage/_user_request_/images/550e8400-e29b-41d4-a716-446655440000" -Method Delete
```

**Response:**
```json
{
  "message": "Image deleted successfully",
  "image_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

## Using cURL (Alternative)

If you prefer cURL, you can use Git Bash or install cURL for Windows:

### Upload Image
```bash
curl -X POST http://localhost:4566/restapis/test/stage/_user_request_/images/upload \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user123","content_type":"image/jpeg","tags":["test"],"description":"Test image"}'
```

### List Images
```bash
curl "http://localhost:4566/restapis/test/stage/_user_request_/images?user_id=user123"
```

### Download Image
```bash
curl "http://localhost:4566/restapis/test/stage/_user_request_/images/{image_id}/download"
```

### Delete Image
```bash
curl -X DELETE "http://localhost:4566/restapis/test/stage/_user_request_/images/{image_id}"
```

## Project Structure

```
realcloud/
├── lambda_function.py          # Main Lambda handler
├── requirements.txt            # Python dependencies
├── test_unit.py                # Unit tests with moto
├── test_integration.py         # Integration tests with LocalStack
├── docker-compose.yml          # LocalStack Docker configuration
├── setup_localstack.ps1        # Windows setup script
├── setup_localstack.sh         # Linux/Mac setup script
├── deploy.sh                   # AWS deployment script
├── openapi.yaml                # API documentation
└── README.md                   # This file
```

## Environment Variables

The Lambda function uses the following environment variables:

- `S3_BUCKET`: S3 bucket name (default: `image-upload-bucket`)
- `DYNAMODB_TABLE`: DynamoDB table name (default: `image-metadata`)
- `PRESIGNED_URL_EXPIRATION`: URL expiration in seconds (default: `3600`)

## Troubleshooting

### LocalStack not starting
- Make sure Docker Desktop is running
- Check if port 4566 is available: `netstat -an | findstr 4566`

### AWS CLI not found
- Install AWS CLI or use: `pip install awscli`
- Verify installation: `aws --version`

### Python module not found
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Port already in use
- Stop any service using port 4566
- Or change the port in `docker-compose.yml`

## Stopping Services

To stop LocalStack:
```powershell
docker-compose down
```

## Deployment to AWS

1. Configure AWS CLI with your credentials:
```powershell
aws configure
```

2. Create necessary IAM roles and policies
3. Create S3 bucket and DynamoDB table in AWS
4. Update environment variables in `deploy.sh`
5. Run deployment script:
```powershell
.\deploy.sh
```

## API Documentation

Full API documentation is available in `openapi.yaml`. You can view it using:
- Swagger Editor: [editor.swagger.io](https://editor.swagger.io/)
- Import the `openapi.yaml` file

## Support

For queries, contact:
- WhatsApp: 9886498481
- Email: shricharan@unloadin.com

## License

This project is provided as-is for educational and development purposes.


