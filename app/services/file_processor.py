"""
File processing service for various medical claims data formats
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Union
import logging
import os
import PyPDF2
import pytesseract
from PIL import Image
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class FileProcessor:
    """Service for processing various file formats"""
    
    def __init__(self):
        self.supported_formats = {
            'csv': self._process_csv,
            'xlsx': self._process_excel,
            'xls': self._process_excel,
            'pdf': self._process_pdf,
            'jpg': self._process_image,
            'jpeg': self._process_image,
            'png': self._process_image
        }
    
    def process_claims_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Process structured claims data"""
        try:
            # Clean and validate data
            processed_data = data.copy()
            
            # Standardize column names
            processed_data = self._standardize_columns(processed_data)
            
            # Clean data types
            processed_data = self._clean_data_types(processed_data)
            
            # Validate required fields
            processed_data = self._validate_required_fields(processed_data)
            
            # Add processing metadata
            processed_data['processed_at'] = datetime.now()
            processed_data['data_source'] = 'file_upload'
            
            logger.info(f"Processed {len(processed_data)} claims records")
            return processed_data
            
        except Exception as e:
            logger.error(f"Error processing claims data: {e}")
            raise
    
    def process_file(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """Process a file based on its type"""
        try:
            if file_type not in self.supported_formats:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            processor = self.supported_formats[file_type]
            result = processor(file_path)
            
            logger.info(f"File processed successfully: {file_path}")
            return result
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {e}")
            raise
    
    def _process_csv(self, file_path: str) -> Dict[str, Any]:
        """Process CSV file"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            data = None
            
            for encoding in encodings:
                try:
                    data = pd.read_csv(file_path, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if data is None:
                raise ValueError("Could not read CSV file with any supported encoding")
            
            # Process the data
            processed_data = self.process_claims_data(data)
            
            return {
                'type': 'structured',
                'data': processed_data,
                'record_count': len(processed_data),
                'columns': list(processed_data.columns)
            }
            
        except Exception as e:
            logger.error(f"Error processing CSV file: {e}")
            raise
    
    def _process_excel(self, file_path: str) -> Dict[str, Any]:
        """Process Excel file"""
        try:
            # Read Excel file
            excel_file = pd.ExcelFile(file_path)
            
            # Get all sheet names
            sheet_names = excel_file.sheet_names
            
            # Process each sheet
            processed_sheets = {}
            total_records = 0
            
            for sheet_name in sheet_names:
                try:
                    sheet_data = pd.read_excel(file_path, sheet_name=sheet_name)
                    processed_sheet = self.process_claims_data(sheet_data)
                    processed_sheets[sheet_name] = processed_sheet
                    total_records += len(processed_sheet)
                except Exception as e:
                    logger.warning(f"Error processing sheet {sheet_name}: {e}")
                    continue
            
            return {
                'type': 'structured',
                'sheets': processed_sheets,
                'record_count': total_records,
                'sheet_names': sheet_names
            }
            
        except Exception as e:
            logger.error(f"Error processing Excel file: {e}")
            raise
    
    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process PDF file"""
        try:
            # Extract text from PDF
            extracted_text = self.extract_text_from_document(file_path)
            
            # Process unstructured text
            processed_text = self.process_unstructured_text(extracted_text)
            
            return {
                'type': 'unstructured',
                'text': extracted_text,
                'processed_text': processed_text,
                'word_count': len(extracted_text.split()),
                'char_count': len(extracted_text)
            }
            
        except Exception as e:
            logger.error(f"Error processing PDF file: {e}")
            raise
    
    def _process_image(self, file_path: str) -> Dict[str, Any]:
        """Process image file"""
        try:
            # Extract text from image using OCR
            extracted_text = self.extract_text_from_image(file_path)
            
            # Process unstructured text
            processed_text = self.process_unstructured_text(extracted_text)
            
            return {
                'type': 'unstructured',
                'text': extracted_text,
                'processed_text': processed_text,
                'word_count': len(extracted_text.split()),
                'char_count': len(extracted_text)
            }
            
        except Exception as e:
            logger.error(f"Error processing image file: {e}")
            raise
    
    def extract_text_from_document(self, file_path: str) -> str:
        """Extract text from PDF document"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text.strip()
                
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_text_from_image(self, file_path: str) -> str:
        """Extract text from image using OCR"""
        try:
            # Open image
            image = Image.open(file_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Extract text using OCR
            text = pytesseract.image_to_string(image)
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from image: {e}")
            return ""
    
    def process_unstructured_text(self, text: str) -> Dict[str, Any]:
        """Process unstructured text data"""
        try:
            if not text or not isinstance(text, str):
                return {
                    'processed_text': '',
                    'entities': {},
                    'word_count': 0,
                    'char_count': 0
                }
            
            # Clean text
            cleaned_text = self._clean_text(text)
            
            # Extract entities
            entities = self._extract_medical_entities(cleaned_text)
            
            # Extract key information
            key_info = self._extract_key_information(cleaned_text)
            
            return {
                'processed_text': cleaned_text,
                'entities': entities,
                'key_information': key_info,
                'word_count': len(cleaned_text.split()),
                'char_count': len(cleaned_text)
            }
            
        except Exception as e:
            logger.error(f"Error processing unstructured text: {e}")
            return {
                'processed_text': text,
                'entities': {},
                'word_count': 0,
                'char_count': 0
            }
    
    def _standardize_columns(self, data: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names"""
        try:
            # Create mapping for common column name variations
            column_mapping = {
                'claim_id': ['claim_id', 'claimid', 'claim_number', 'claimnumber'],
                'patient_id': ['patient_id', 'patientid', 'patient_number', 'patientnumber'],
                'provider_id': ['provider_id', 'providerid', 'provider_number', 'providernumber'],
                'billing_amount': ['billing_amount', 'billingamount', 'amount', 'total_amount', 'totalamount'],
                'service_date': ['service_date', 'servicedate', 'date_of_service', 'dateofservice'],
                'diagnosis_codes': ['diagnosis_codes', 'diagnosiscodes', 'icd_codes', 'icdcodes'],
                'procedure_codes': ['procedure_codes', 'procedurecodes', 'cpt_codes', 'cptcodes']
            }
            
            # Rename columns based on mapping
            for standard_name, variations in column_mapping.items():
                for col in data.columns:
                    if col.lower() in [v.lower() for v in variations]:
                        data = data.rename(columns={col: standard_name})
                        break
            
            return data
            
        except Exception as e:
            logger.error(f"Error standardizing columns: {e}")
            return data
    
    def _clean_data_types(self, data: pd.DataFrame) -> pd.DataFrame:
        """Clean and convert data types"""
        try:
            # Convert numeric columns
            numeric_columns = ['billing_amount', 'allowed_amount', 'copay_amount', 
                              'deductible_amount', 'coinsurance_amount']
            
            for col in numeric_columns:
                if col in data.columns:
                    data[col] = pd.to_numeric(data[col], errors='coerce')
                    data[col] = data[col].fillna(0)
            
            # Convert date columns
            date_columns = ['service_date', 'claim_date', 'date_of_birth']
            for col in date_columns:
                if col in data.columns:
                    data[col] = pd.to_datetime(data[col], errors='coerce')
            
            # Convert list columns (JSON strings)
            list_columns = ['diagnosis_codes', 'procedure_codes']
            for col in list_columns:
                if col in data.columns:
                    data[col] = data[col].apply(self._parse_list_column)
            
            return data
            
        except Exception as e:
            logger.error(f"Error cleaning data types: {e}")
            return data
    
    def _parse_list_column(self, value) -> List[str]:
        """Parse list column values"""
        try:
            if pd.isna(value) or value == '':
                return []
            
            if isinstance(value, list):
                return value
            
            if isinstance(value, str):
                # Try to parse as JSON
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    # Split by common delimiters
                    return [item.strip() for item in value.split(',')]
            
            return []
            
        except Exception as e:
            logger.error(f"Error parsing list column: {e}")
            return []
    
    def _validate_required_fields(self, data: pd.DataFrame) -> pd.DataFrame:
        """Validate required fields"""
        try:
            required_fields = ['claim_id', 'patient_id', 'provider_id', 'billing_amount']
            
            # Add validation flags
            for field in required_fields:
                if field in data.columns:
                    data[f'{field}_valid'] = ~data[field].isna()
                else:
                    data[f'{field}_valid'] = False
            
            # Add overall validation flag
            data['is_valid'] = data[[f'{field}_valid' for field in required_fields if field in data.columns]].all(axis=1)
            
            return data
            
        except Exception as e:
            logger.error(f"Error validating required fields: {e}")
            return data
    
    def _clean_text(self, text: str) -> str:
        """Clean unstructured text"""
        try:
            if not isinstance(text, str):
                return ""
            
            # Remove extra whitespace
            text = ' '.join(text.split())
            
            # Remove special characters but keep medical terminology
            import re
            text = re.sub(r'[^\w\s\-\.]', ' ', text)
            
            # Convert to lowercase
            text = text.lower()
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error cleaning text: {e}")
            return text
    
    def _extract_medical_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract medical entities from text"""
        try:
            import re
            
            entities = {
                'diagnosis_codes': [],
                'procedure_codes': [],
                'medications': [],
                'body_parts': [],
                'symptoms': []
            }
            
            # Extract ICD-10 codes
            icd_pattern = r'\b[A-Z]\d{2}(?:\.\d{1,3})?\b'
            entities['diagnosis_codes'] = list(set(re.findall(icd_pattern, text.upper())))
            
            # Extract CPT codes
            cpt_pattern = r'\b\d{5}\b'
            entities['procedure_codes'] = list(set(re.findall(cpt_pattern, text)))
            
            # Extract medications (simple pattern)
            medication_patterns = [
                r'\b(?:mg|mcg|ml|tablet|capsule|injection)\b',
                r'\b(?:prescribed|medication|drug|medicine)\b'
            ]
            
            for pattern in medication_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                entities['medications'].extend(matches)
            
            return entities
            
        except Exception as e:
            logger.error(f"Error extracting medical entities: {e}")
            return {}
    
    def _extract_key_information(self, text: str) -> Dict[str, Any]:
        """Extract key information from text"""
        try:
            import re
            
            key_info = {
                'amounts': [],
                'dates': [],
                'phone_numbers': [],
                'email_addresses': []
            }
            
            # Extract monetary amounts
            amount_pattern = r'\$[\d,]+\.?\d*'
            key_info['amounts'] = re.findall(amount_pattern, text)
            
            # Extract dates
            date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
            key_info['dates'] = re.findall(date_pattern, text)
            
            # Extract phone numbers
            phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
            key_info['phone_numbers'] = re.findall(phone_pattern, text)
            
            # Extract email addresses
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            key_info['email_addresses'] = re.findall(email_pattern, text)
            
            return key_info
            
        except Exception as e:
            logger.error(f"Error extracting key information: {e}")
            return {}

