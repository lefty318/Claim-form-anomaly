"""
Data processing pipeline for medical claims data
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime
import re
import json

logger = logging.getLogger(__name__)


class MedicalClaimsProcessor:
    """Data processor for medical claims data"""
    
    def __init__(self):
        self.icd10_pattern = re.compile(r'^[A-Z]\d{2}(\.\d{1,3})?$')
        self.cpt_pattern = re.compile(r'^\d{5}$')
        
    def process_structured_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Process structured claim data"""
        try:
            # Create a copy to avoid modifying original data
            processed_data = data.copy()
            
            # Clean and validate data
            processed_data = self._clean_structured_data(processed_data)
            
            # Feature engineering
            processed_data = self._engineer_features(processed_data)
            
            # Validate data quality
            processed_data = self._validate_data_quality(processed_data)
            
            logger.info(f"Processed {len(processed_data)} structured claims")
            return processed_data
            
        except Exception as e:
            logger.error(f"Error processing structured data: {e}")
            raise
    
    def process_unstructured_data(self, text_data: List[str]) -> Dict[str, Any]:
        """Process unstructured text data (medical notes, descriptions)"""
        try:
            processed_texts = []
            
            for text in text_data:
                if pd.isna(text) or text == "":
                    continue
                    
                # Clean text
                cleaned_text = self._clean_text(text)
                
                # Extract medical entities
                entities = self._extract_medical_entities(cleaned_text)
                
                processed_texts.append({
                    'original_text': text,
                    'cleaned_text': cleaned_text,
                    'entities': entities,
                    'word_count': len(cleaned_text.split()),
                    'char_count': len(cleaned_text)
                })
            
            logger.info(f"Processed {len(processed_texts)} unstructured texts")
            return {
                'processed_texts': processed_texts,
                'total_texts': len(processed_texts)
            }
            
        except Exception as e:
            logger.error(f"Error processing unstructured data: {e}")
            raise
    
    def _clean_structured_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Clean structured claim data"""
        # Remove duplicates
        data = data.drop_duplicates()
        
        # Clean numeric columns
        numeric_columns = ['billing_amount', 'allowed_amount', 'copay_amount', 
                          'deductible_amount', 'coinsurance_amount']
        
        for col in numeric_columns:
            if col in data.columns:
                data[col] = pd.to_numeric(data[col], errors='coerce')
                data[col] = data[col].fillna(0)
        
        # Clean date columns
        date_columns = ['claim_date', 'service_date', 'date_of_birth']
        for col in date_columns:
            if col in data.columns:
                data[col] = pd.to_datetime(data[col], errors='coerce')
        
        # Clean text columns
        text_columns = ['first_name', 'last_name', 'provider_name', 'diagnosis_description']
        for col in text_columns:
            if col in data.columns:
                data[col] = data[col].astype(str).str.strip().str.title()
        
        return data
    
    def _engineer_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Engineer features for anomaly detection"""
        # Time-based features
        if 'service_date' in data.columns:
            data['service_year'] = data['service_date'].dt.year
            data['service_month'] = data['service_date'].dt.month
            data['service_day_of_week'] = data['service_date'].dt.dayofweek
            data['service_quarter'] = data['service_date'].dt.quarter
        
        # Billing amount features
        if 'billing_amount' in data.columns:
            data['billing_amount_log'] = np.log1p(data['billing_amount'])
            data['billing_amount_sqrt'] = np.sqrt(data['billing_amount'])
            
            # Calculate billing statistics by provider
            provider_stats = data.groupby('provider_id')['billing_amount'].agg([
                'mean', 'std', 'min', 'max', 'count'
            ]).add_prefix('provider_billing_')
            
            data = data.merge(provider_stats, left_on='provider_id', right_index=True, how='left')
        
        # Diagnosis code features
        if 'diagnosis_codes' in data.columns:
            data['diagnosis_count'] = data['diagnosis_codes'].apply(
                lambda x: len(x) if isinstance(x, list) else 0
            )
            data['has_primary_diagnosis'] = data['diagnosis_codes'].apply(
                lambda x: len(x) > 0 if isinstance(x, list) else False
            )
        
        # Procedure code features
        if 'procedure_codes' in data.columns:
            data['procedure_count'] = data['procedure_codes'].apply(
                lambda x: len(x) if isinstance(x, list) else 0
            )
            data['has_procedures'] = data['procedure_codes'].apply(
                lambda x: len(x) > 0 if isinstance(x, list) else False
            )
        
        # Patient age calculation
        if 'date_of_birth' in data.columns and 'service_date' in data.columns:
            data['patient_age'] = (data['service_date'] - data['date_of_birth']).dt.days / 365.25
        
        return data
    
    def _validate_data_quality(self, data: pd.DataFrame) -> pd.DataFrame:
        """Validate data quality and flag issues"""
        # Add data quality flags
        data['has_missing_critical_fields'] = (
            data[['patient_id', 'provider_id', 'billing_amount', 'service_date']].isnull().any(axis=1)
        )
        
        # Validate diagnosis codes format
        if 'diagnosis_codes' in data.columns:
            data['invalid_diagnosis_codes'] = data['diagnosis_codes'].apply(
                lambda x: self._validate_diagnosis_codes(x) if isinstance(x, list) else True
            )
        
        # Validate procedure codes format
        if 'procedure_codes' in data.columns:
            data['invalid_procedure_codes'] = data['procedure_codes'].apply(
                lambda x: self._validate_procedure_codes(x) if isinstance(x, list) else True
            )
        
        # Validate billing amounts
        if 'billing_amount' in data.columns:
            data['negative_billing'] = data['billing_amount'] < 0
            data['excessive_billing'] = data['billing_amount'] > 100000  # Flag amounts > $100k
        
        return data
    
    def _clean_text(self, text: str) -> str:
        """Clean unstructured text data"""
        if not isinstance(text, str):
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove special characters but keep medical terminology
        text = re.sub(r'[^\w\s\-\.]', ' ', text)
        
        # Convert to lowercase
        text = text.lower()
        
        return text
    
    def _extract_medical_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract medical entities from text"""
        entities = {
            'diagnosis_codes': [],
            'procedure_codes': [],
            'medications': [],
            'body_parts': [],
            'symptoms': []
        }
        
        # Extract ICD-10 codes
        icd_codes = re.findall(r'\b[A-Z]\d{2}(?:\.\d{1,3})?\b', text.upper())
        entities['diagnosis_codes'] = list(set(icd_codes))
        
        # Extract CPT codes
        cpt_codes = re.findall(r'\b\d{5}\b', text)
        entities['procedure_codes'] = list(set(cpt_codes))
        
        # Simple medication extraction (can be enhanced with NER)
        medication_patterns = [
            r'\b(?:mg|mcg|ml|tablet|capsule|injection)\b',
            r'\b(?:prescribed|medication|drug|medicine)\b'
        ]
        
        for pattern in medication_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['medications'].extend(matches)
        
        return entities
    
    def _validate_diagnosis_codes(self, codes: List[str]) -> bool:
        """Validate ICD-10 diagnosis codes format"""
        if not codes:
            return True
        
        for code in codes:
            if not self.icd10_pattern.match(code):
                return False
        return True
    
    def _validate_procedure_codes(self, codes: List[str]) -> bool:
        """Validate CPT procedure codes format"""
        if not codes:
            return True
        
        for code in codes:
            if not self.cpt_pattern.match(code):
                return False
        return True
    
    def detect_duplicate_claims(self, data: pd.DataFrame) -> pd.DataFrame:
        """Detect potential duplicate claims"""
        # Group by key fields to find duplicates
        duplicate_fields = ['patient_id', 'provider_id', 'service_date', 'billing_amount']
        available_fields = [col for col in duplicate_fields if col in data.columns]
        
        if len(available_fields) < 2:
            data['is_duplicate'] = False
            return data
        
        # Find duplicates based on available fields
        duplicates = data.duplicated(subset=available_fields, keep=False)
        data['is_duplicate'] = duplicates
        
        # Calculate duplicate count per group
        duplicate_counts = data.groupby(available_fields).size()
        data['duplicate_count'] = data.set_index(available_fields).index.map(duplicate_counts)
        
        return data
    
    def calculate_provider_risk_metrics(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate provider risk metrics"""
        if 'provider_id' not in data.columns:
            return data
        
        # Calculate provider statistics
        provider_stats = data.groupby('provider_id').agg({
            'billing_amount': ['mean', 'std', 'count', 'sum'],
            'claim_id': 'nunique',
            'patient_id': 'nunique'
        }).round(2)
        
        provider_stats.columns = ['_'.join(col).strip() for col in provider_stats.columns]
        provider_stats = provider_stats.reset_index()
        
        # Calculate risk metrics
        provider_stats['avg_claim_amount'] = provider_stats['billing_amount_mean']
        provider_stats['billing_volatility'] = provider_stats['billing_amount_std'] / provider_stats['billing_amount_mean']
        provider_stats['total_billing'] = provider_stats['billing_amount_sum']
        provider_stats['claim_frequency'] = provider_stats['billing_amount_count']
        provider_stats['unique_patients'] = provider_stats['patient_id_nunique']
        
        # Merge back to original data
        data = data.merge(
            provider_stats[['provider_id', 'avg_claim_amount', 'billing_volatility', 
                          'total_billing', 'claim_frequency', 'unique_patients']],
            on='provider_id',
            how='left'
        )
        
        return data

