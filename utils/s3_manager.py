import os
import requests
from dotenv import load_dotenv
from utils.logging_config import logger  # Import the logger
import boto3

class FileManager:
    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()        
        self.file_location = os.getenv("LOCAL_DATA_FOLDER_PATH")
        self.bucket_name = os.getenv("S3_BUCKET") 
        # self.s3_endpoint_url = os.getenv("S3_ENDPOINT")        
        if not all([self.file_location]):
            logger.error("Missing required environment variables. Ensure that DATA_FOLDER_PATH are set.")
            raise ValueError("Missing required environment variables.")        
        
        self.s3 = boto3.client(
            "s3",
            endpoint_url=os.getenv("S3_ENDPOINT"),
            # config=boto3.session.Config(signature_version="s3v4"),
            verify=False,           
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

                    full_path_name = os.path.join(os.getenv("S3_DOWNLOAD_PATH"), key)
                    # parent_folder = pathlib.Path(full_path_name).parent
                    # os.makedirs(parent_folder, exist_ok=True)
                    with open(full_path_name, "wb") as fp:
                        fp.write(response.content)
            
        except requests.exceptions.HTTPError as http_err:
            logger.error(f"HTTP error occurred while uploading model files: {http_err}")            
        except Exception as e:
            logger.error(f"Error while uploading model files: {e}")  
            
        
        
