import pytest
import json
import requests
import time
import os
from decimal import Decimal


# LocalStack endpoint
LOCALSTACK_ENDPOINT = os.environ.get('LOCALSTACK_ENDPOINT', 'http://localhost:4566')
API_ENDPOINT = os.environ.get('API_ENDPOINT', f'{LOCALSTACK_ENDPOINT}/restapis/test/stage/_user_request_/images')


@pytest.fixture(scope='module')
def setup_integration():
    """Setup for integration tests - assumes LocalStack is running"""
    # Wait a bit for services to be ready
    time.sleep(2)
    yield


def test_upload_image_integration(setup_integration):
    """Integration test for image upload"""
    payload = {
        'user_id': 'user123',
        'content_type': 'image/jpeg',
        'tags': ['test', 'integration'],
        'description': 'Integration test image'
    }
    
    response = requests.post(
        f'{API_ENDPOINT}/upload',
        json=payload,
        headers={'Content-Type': 'application/json'}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert 'image_id' in data
    assert 'presigned_url' in data
    return data['image_id']


def test_list_images_integration(setup_integration):
    """Integration test for listing images"""
    # First upload an image
    upload_payload = {
        'user_id': 'user456',
        'tags': ['nature'],
        'description': 'Nature image'
    }
    
    upload_response = requests.post(
        f'{API_ENDPOINT}/upload',
        json=upload_payload
    )
    assert upload_response.status_code == 200
    
    # List images
    list_response = requests.get(
        f'{API_ENDPOINT}',
        params={'user_id': 'user456'}
    )
    
    assert list_response.status_code == 200
    data = list_response.json()
    assert 'images' in data
    assert 'count' in data
    assert data['count'] >= 1


def test_download_image_integration(setup_integration):
    """Integration test for image download"""
    # Upload an image
    upload_payload = {
        'user_id': 'user789',
        'content_type': 'image/png'
    }
    
    upload_response = requests.post(
        f'{API_ENDPOINT}/upload',
        json=upload_payload
    )
    assert upload_response.status_code == 200
    image_id = upload_response.json()['image_id']
    
    # Download the image
    download_response = requests.get(
        f'{API_ENDPOINT}/{image_id}/download'
    )
    
    assert download_response.status_code == 200
    data = download_response.json()
    assert 'presigned_url' in data
    assert data['image_id'] == image_id


def test_delete_image_integration(setup_integration):
    """Integration test for image deletion"""
    # Upload an image
    upload_payload = {
        'user_id': 'user999',
        'content_type': 'image/jpeg'
    }
    
    upload_response = requests.post(
        f'{API_ENDPOINT}/upload',
        json=upload_payload
    )
    assert upload_response.status_code == 200
    image_id = upload_response.json()['image_id']
    
    # Delete the image
    delete_response = requests.delete(
        f'{API_ENDPOINT}/{image_id}'
    )
    
    assert delete_response.status_code == 200
    data = delete_response.json()
    assert data['message'] == 'Image deleted successfully'
    
    # Verify it's deleted
    download_response = requests.get(
        f'{API_ENDPOINT}/{image_id}/download'
    )
    assert download_response.status_code == 404


