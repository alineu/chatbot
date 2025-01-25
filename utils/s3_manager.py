import os
import requests
from dotenv import load_dotenv
from utils.logging_config import logger  # Import the logger
import boto3

# ali: TODO: tests

class FileManager:
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()        
        self.file_location = os.getenv("PDF_LOCAL_FOLDER_PATH")
        self.bucket_name = os.getenv("PDF_S3_BUCKET")       
        if not all([self.file_location]):
            logger.error("Missing required environment variables. Ensure that PDF_LOCAL_FOLDER_PATH are set.")
            raise ValueError("Missing required environment variables.")        
        
        self.s3 = boto3.client(
            "s3",
            verify=False      
        )
               
    def download_s3_pdf_files(self):
        try:
            logger.info("download files from s3")
                    
            doctype_bucket = self.s3.list_objects(Bucket=self.bucket_name)["Contents"]
            self.logger.info(f"\nBUCKET: {len(doctype_bucket)}\n")

            for _file in doctype_bucket:
                key = _file.get("Key")
                url = self.generate_presigned_url(
                    self.s3, "get_object", {"Bucket": self.bucket_name, "Key": key}, 3600
                )

                response = requests.get(url=url)

                if response is not None:
                    self.logger.info(
                        f"File fetched from S3: {response.status_code} - {key}"
                    )

                    full_path_name = os.path.join(os.getenv("PDF_LOCAL_FOLDER_PATH"), key)
                    with open(full_path_name, "wb") as fp:
                        fp.write(response.content)
            
        except requests.exceptions.HTTPError as http_err:
            logger.error(f"HTTP error occurred while uploading model files: {http_err}")            
        except Exception as e:
            logger.error(f"Error while uploading model files: {e}")  
            
        
        
