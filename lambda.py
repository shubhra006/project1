import json
import boto3
import base64
import uuid
import os
import hashlib

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('table006')
s3 = boto3.client('s3')
bucket_name = 'mybuckets654'

def hash_password(password, salt=None):
    """Hash password with PBKDF2-HMAC."""
    if not salt:
        salt = os.urandom(16)  # Random 16-byte salt
    hashed = hashlib.pbkdf2_hmac(
        'sha256',                # Hash algorithm
        password.encode('utf-8'),# Convert password to bytes
        salt,                    # Salt
        100000                   # Iterations
    )
    return salt.hex() + ":" + hashed.hex()  # Store salt and hash together

def check_password(password, stored_hash):
    """Verify password against stored hash."""
    salt_hex, hash_hex = stored_hash.split(":")
    salt = bytes.fromhex(salt_hex)
    new_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000
    )
    return new_hash.hex() == hash_hex

def lambda_handler(event, context):
    method = event['httpMethod']

    if method == 'POST':
        try:
            body = json.loads(event['body'])
            id = str(uuid.uuid4())
            password = body.get('password')
            photos = body.get('photos')  # List of base64 strings

            if not password or not photos:
                return response(400, 'Password and photos are required')

            # Hash password
            hashed_password = hash_password(password)

            photo_keys = []
            for img in photos:
                if "," in img:
                    img_data = base64.b64decode(img.split(',')[1])
                else:
                    img_data = base64.b64decode(img)

                photo_id = str(uuid.uuid4())
                key = f"photo/{id}/{photo_id}.jpg"
                s3.put_object(Bucket=bucket_name, Key=key, Body=img_data, ContentType='image/jpeg')
                photo_keys.append(key)

            # Store in DynamoDB
            table.put_item(Item={
                'id': id,
                'password': hashed_password,
                'photo_keys': photo_keys
            })

            return response(200, {'message': 'Upload successful', 'id': id})

        except Exception as e:
            return response(500, f"Error in upload: {str(e)}")

    elif method == 'GET':
        try:
            # Get from query string
            query = event.get('queryStringParameters') or {}
            id = query.get('id')
            password = query.get('password')

            if not id or not password:
                return response(400, 'ID and password required')

            # Fetch item
            item = table.get_item(Key={'id': id}).get('Item')
            if not item:
                return response(404, 'Invalid ID')

            # Check password
            if not check_password(password, item['password']):
                return response(403, 'Invalid password')

            # Generate signed URLs
            signed_urls = [
                s3.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': bucket_name, 'Key': key},
                    ExpiresIn=3600  # 1 hour
                )
                for key in item['photo_keys']
            ]

            return response(200, {'photos': signed_urls})

        except Exception as e:
            return response(500, f"Error in viewing: {str(e)}")

    else:
        return response(405, 'Method not allowed')

def response(status, body):
    return {
        'statusCode': status,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
        },
        'body': json.dumps(body)
    }
