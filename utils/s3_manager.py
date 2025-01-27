"""
S3 Manager Module

This module provides a class to interact with Amazon S3 for handling PDF file 
storage and retrieval. It facilitates downloading files from an S3 bucket to a 
local directory for further processing.

Key Features:
- Downloading PDF files from an S3 bucket to a local directory.
- Handling AWS authentication errors gracefully.
- Logging information about the download process and errors.

Classes:
    - S3Manager: Handles all interactions with S3, including listing and downloading files.

Example Usage:
    s3_manager = S3Manager(bucket_name="my-pdf-bucket")
    s3_manager.download_files(local_path="./data")
    
Dependencies:
    - boto3: AWS SDK for Python for S3 operations.
    - logging: Provides logging for error and information tracking.

Environment Variables Required:
    - AWS_ACCESS_KEY_ID
    - AWS_SECRET_ACCESS_KEY
    - AWS_REGION
"""

import os
from config.logging_config import logger
from botocore.exceptions import BotoCoreError, NoCredentialsError
import boto3
from botocore.config import Config

s3_config = Config(signature_version='s3v4')

class S3Manager:
    def __init__(self, bucket_name):
        self.bucket_name = bucket_name
        self.s3 = boto3.client("s3")
            
    def download_files(self, local_path):
        try:
            logger.info("Starting download of PDF files from S3 bucket.")
            os.makedirs(local_path, exist_ok=True)
            
            # List objects in the S3 bucket
            response = self.s3.list_objects_v2(Bucket=self.bucket_name)
            if 'Contents' not in response:
                logger.info("No files found in the bucket.")
                return
            
            # Download each PDF file
            for obj in response['Contents']:
                key = obj["Key"]
                logger.info(f"Downloading: {key}")

                file_path = os.path.join(local_path, key)
                self.s3.download_file(self.bucket_name, key, file_path)

                logger.info(f"File downloaded successfully: {file_path}")

        except NoCredentialsError:
            logger.error("AWS credentials not found. Please check your environment configuration.")
        except BotoCoreError as boto_err:
            logger.error(f"Error while accessing S3: {boto_err}")
        except Exception as e:
            logger.error(f"An error occurred while downloading files: {e}")
            
        
        
