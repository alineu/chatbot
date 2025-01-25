import os
import requests
from dotenv import load_dotenv
from utils.logging_config import logger  # Import the logger
from botocore.exceptions import BotoCoreError, NoCredentialsError
import boto3

# ali: TODO: tests

class FileManager:
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()        
        self.local_pdf_folder = os.getenv("PDF_LOCAL_FOLDER_PATH")
        self.bucket_name = os.getenv("PDF_S3_BUCKET")       
        if not all([self.local_pdf_folder]):
            logger.error("Missing required environment variables. Ensure that PDF_LOCAL_FOLDER_PATH are set.")
            raise ValueError("Missing required environment variables.")        
        
        self.s3 = boto3.client(
            "s3"     
        )
               
    # def download_s3_pdf_files(self):
    #     try:
    #         logger.info("download files from s3")
                    
    #         doctype_bucket = self.s3.list_objects(Bucket=self.bucket_name)["Contents"]
    #         logger.info(f"\nBUCKET: {len(doctype_bucket)}\n")

    #         for _file in doctype_bucket:
    #             key = _file.get("Key")
    #             url = self.generate_presigned_url(
    #                 self.s3, "get_object", {"Bucket": self.bucket_name, "Key": key}, 3600
    #             )

    #             response = requests.get(url=url)

    #             if response is not None:
    #                 self.logger.info(
    #                     f"File fetched from S3: {response.status_code} - {key}"
    #                 )

    #                 full_path_name = os.path.join(os.getenv("PDF_LOCAL_FOLDER_PATH"), key)
    #                 with open(full_path_name, "wb") as fp:
    #                     fp.write(response.content)
            
    #     except requests.exceptions.HTTPError as http_err:
    #         logger.error(f"HTTP error occurred while uploading model files: {http_err}")            
    #     except Exception as e:
    #         logger.error(f"Error while uploading model files: {e}")  
            
            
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
            
        
        
