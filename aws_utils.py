import boto3
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from config import Config
import time

logger = logging.getLogger(__name__)

class AWSUtils:
    
    def __init__(self):
        self.aws_available = bool(Config.AWS_ACCESS_KEY_ID and Config.AWS_SECRET_ACCESS_KEY)
        
        if self.aws_available:
            try:
                self.session = boto3.Session(
                    aws_access_key_id=Config.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=Config.AWS_SECRET_ACCESS_KEY,
                    region_name=Config.AWS_REGION
                )
                
                self.kinesis_client = self.session.client('kinesis')
                self.dynamodb_client = self.session.client('dynamodb')
                self.dynamodb_resource = self.session.resource('dynamodb')
                self.comprehend_client = self.session.client('comprehend')
                self.s3_client = self.session.client('s3')
                self.stepfunctions_client = self.session.client('stepfunctions')
                
                logger.info("AWS clients initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize AWS clients: {e}")
                self.aws_available = False
        else:
            logger.warning("AWS credentials not configured")
            self.kinesis_client = None
            self.dynamodb_client = None
            self.dynamodb_resource = None
            self.comprehend_client = None
            self.s3_client = None
            self.stepfunctions_client = None
    
    def put_kinesis_record(self, stream_name: str, data: Dict, partition_key: str) -> Optional[Dict]:
        if not self.aws_available or not self.kinesis_client:
            logger.warning("Kinesis not available - skipping record")
            return None
        
        try:
            response = self.kinesis_client.put_record(
                StreamName=stream_name,
                Data=json.dumps(data),
                PartitionKey=partition_key
            )
            logger.debug(f"Put record to Kinesis stream {stream_name}")
            return response
        except Exception as e:
            logger.error(f"Error putting record to Kinesis: {e}")
            return None
    
    def put_kinesis_records_batch(self, stream_name: str, records: List[Dict]) -> Optional[Dict]:
        if not self.aws_available or not self.kinesis_client:
            logger.warning("Kinesis not available - skipping batch")
            return None
        
        try:
            kinesis_records = [
                {
                    'Data': json.dumps(record['data']),
                    'PartitionKey': record['partition_key']
                }
                for record in records
            ]
            
            response = self.kinesis_client.put_records(
                StreamName=stream_name,
                Records=kinesis_records
            )
            logger.info(f"Put {len(records)} records to Kinesis stream {stream_name}")
            return response
        except Exception as e:
            logger.error(f"Error putting batch records to Kinesis: {e}")
            return None
    
    def put_dynamodb_item(self, table_name: str, item: Dict) -> bool:
        if not self.aws_available or not self.dynamodb_resource:
            logger.warning("DynamoDB not available - skipping item")
            return False
        
        try:
            table = self.dynamodb_resource.Table(table_name)
            table.put_item(Item=item)
            logger.debug(f"Put item to DynamoDB table {table_name}")
            return True
        except Exception as e:
            logger.error(f"Error putting item to DynamoDB: {e}")
            return False
    
    def get_dynamodb_item(self, table_name: str, key: Dict) -> Optional[Dict]:
        if not self.aws_available or not self.dynamodb_resource:
            logger.warning("DynamoDB not available")
            return None
        
        try:
            table = self.dynamodb_resource.Table(table_name)
            response = table.get_item(Key=key)
            return response.get('Item')
        except Exception as e:
            logger.error(f"Error getting item from DynamoDB: {e}")
            return None
    
    def query_dynamodb(self, table_name: str, key_condition_expression: str, 
                       expression_attribute_values: Dict) -> List[Dict]:
        if not self.aws_available or not self.dynamodb_resource:
            logger.warning("DynamoDB not available")
            return []
        
        try:
            table = self.dynamodb_resource.Table(table_name)
            response = table.query(
                KeyConditionExpression=key_condition_expression,
                ExpressionAttributeValues=expression_attribute_values
            )
            return response.get('Items', [])
        except Exception as e:
            logger.error(f"Error querying DynamoDB: {e}")
            return []
    
    def batch_write_dynamodb(self, table_name: str, items: List[Dict]) -> bool:
        if not self.aws_available or not self.dynamodb_resource:
            logger.warning("DynamoDB not available - skipping batch write")
            return False
        
        try:
            table = self.dynamodb_resource.Table(table_name)
            
            with table.batch_writer() as batch:
                for item in items:
                    batch.put_item(Item=item)
            
            logger.info(f"Batch wrote {len(items)} items to DynamoDB table {table_name}")
            return True
        except Exception as e:
            logger.error(f"Error batch writing to DynamoDB: {e}")
            return False
    
    def detect_sentiment_comprehend(self, text: str, language_code: str = 'en') -> Optional[Dict]:
        if not self.aws_available or not self.comprehend_client:
            logger.warning("Comprehend not available - returning None")
            return None
        
        try:
            if len(text) > 5000:
                text = text[:5000]
            
            response = self.comprehend_client.detect_sentiment(
                Text=text,
                LanguageCode=language_code
            )
            
            return {
                'sentiment': response['Sentiment'],
                'scores': response['SentimentScore']
            }
        except Exception as e:
            logger.error(f"Error detecting sentiment with Comprehend: {e}")
            return None
    
    def batch_detect_sentiment_comprehend(self, texts: List[str], language_code: str = 'en') -> List[Dict]:
        if not self.aws_available or not self.comprehend_client:
            logger.warning("Comprehend not available - returning empty list")
            return []
        
        try:
            truncated_texts = [text[:5000] if len(text) > 5000 else text for text in texts]
            
            batch_size = 25
            all_results = []
            
            for i in range(0, len(truncated_texts), batch_size):
                batch = truncated_texts[i:i + batch_size]
                
                response = self.comprehend_client.batch_detect_sentiment(
                    TextList=batch,
                    LanguageCode=language_code
                )
                
                for result in response.get('ResultList', []):
                    all_results.append({
                        'sentiment': result['Sentiment'],
                        'scores': result['SentimentScore'],
                        'index': result['Index']
                    })
                
                time.sleep(0.05)
            
            return all_results
        except Exception as e:
            logger.error(f"Error batch detecting sentiment with Comprehend: {e}")
            return []
    
    def upload_to_s3(self, bucket_name: str, key: str, data: Any, content_type: str = 'application/json') -> bool:
        if not self.aws_available or not self.s3_client:
            logger.warning("S3 not available - skipping upload")
            return False
        
        try:
            if isinstance(data, dict) or isinstance(data, list):
                data = json.dumps(data)
            
            self.s3_client.put_object(
                Bucket=bucket_name,
                Key=key,
                Body=data,
                ContentType=content_type
            )
            logger.info(f"Uploaded to S3: s3://{bucket_name}/{key}")
            return True
        except Exception as e:
            logger.error(f"Error uploading to S3: {e}")
            return False
    
    def start_step_function_execution(self, state_machine_arn: str, input_data: Dict, 
                                     execution_name: str = None) -> Optional[str]:
        if not self.aws_available or not self.stepfunctions_client:
            logger.warning("Step Functions not available")
            return None
        
        try:
            if not execution_name:
                execution_name = f"execution-{int(datetime.now().timestamp())}"
            
            response = self.stepfunctions_client.start_execution(
                stateMachineArn=state_machine_arn,
                name=execution_name,
                input=json.dumps(input_data)
            )
            
            logger.info(f"Started Step Function execution: {execution_name}")
            return response['executionArn']
        except Exception as e:
            logger.error(f"Error starting Step Function execution: {e}")
            return None

aws_utils = AWSUtils()
