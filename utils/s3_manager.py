import os
from dotenv import load_dotenv
from utils.logging_config import logger  # Import the logger
from botocore.exceptions import BotoCoreError, NoCredentialsError
import boto3
from botocore.config import Config

s3_config = Config(signature_version='s3v4')
# ali: TODO: tests

class S3Manager:
    def __init__(self):
        # Load environment variables from .env file
        self.local_pdf_folder = os.getenv("PDF_LOCAL_FOLDER_PATH")
        self.bucket_name = os.getenv("PDF_S3_BUCKET")       
        if not all([self.local_pdf_folder, self.bucket_name]):
            logger.error("Missing required environment variables. Ensure that PDF_LOCAL_FOLDER_PATH and PDF_S3_BUCKET are set.")
            raise ValueError("Missing required environment variables.")        
        
        self.s3 = boto3.client(
            "s3", 
            config=s3_config, 
            region_name=os.getenv("AWS_REGION")       
        )
            
    def download_s3_pdf_files(self):
        try:
            logger.info("Starting download of PDF files from S3 bucket.")
            os.makedirs(self.local_pdf_folder, exist_ok=True)
            
            # List objects in the S3 bucket
            response = self.s3.list_objects_v2(Bucket=self.bucket_name)
            if 'Contents' not in response:
                logger.info("No files found in the bucket.")
                return
            
            # Download each PDF file
            for obj in response['Contents']:
                key = obj["Key"]
                logger.info(f"Downloading: {key}")

                file_path = os.path.join(self.local_pdf_folder, key)
                self.s3.download_file(self.bucket_name, key, file_path)

                logger.info(f"File downloaded successfully: {file_path}")

        except NoCredentialsError:
            logger.error("AWS credentials not found. Please check your environment configuration.")
        except BotoCoreError as boto_err:
            logger.error(f"Error while accessing S3: {boto_err}")
        except Exception as e:
            logger.error(f"An error occurred while downloading files: {e}")
            
        
        
