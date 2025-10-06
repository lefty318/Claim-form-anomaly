"""
Reports service for generating and managing reports
"""

from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
import os
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import tempfile

logger = logging.getLogger(__name__)


class ReportsService:
    """Service for report generation and management"""
    
    def __init__(self):
        self.reports_dir = "./reports"
        os.makedirs(self.reports_dir, exist_ok=True)
    
    async def generate_anomaly_report(
        self,
        user_id: int,
        report_type: str,
        start_date: datetime,
        end_date: datetime,
        filters: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Generate a comprehensive anomaly detection report"""
        try:
            report_id = f"report_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Generate report based on type
            if report_type == "anomaly_summary":
                report_data = await self._generate_anomaly_summary_report(
                    user_id, start_date, end_date, filters
                )
            elif report_type == "fraud_analysis":
                report_data = await self._generate_fraud_analysis_report(
                    user_id, start_date, end_date, filters
                )
            elif report_type == "provider_risk":
                report_data = await self._generate_provider_risk_report(
                    user_id, start_date, end_date, filters
                )
            else:
                report_data = await self._generate_comprehensive_report(
                    user_id, start_date, end_date, filters
                )
            
            # Generate PDF report
            file_path = await self._generate_pdf_report(report_id, report_data)
            
            return {
                'report_id': report_id,
                'report_type': report_type,
                'status': 'completed',
                'created_at': datetime.now().isoformat(),
                'file_path': file_path,
                'summary': report_data.get('summary', {})
            }
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return {
                'report_id': report_id,
                'report_type': report_type,
                'status': 'failed',
                'created_at': datetime.now().isoformat(),
                'error': str(e)
            }
    
    async def _generate_anomaly_summary_report(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        filters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate anomaly summary report"""
        try:
            # This would typically query the database for actual data
            # For now, return sample data
            summary = {
                'total_claims': 1000,
                'anomalies_detected': 150,
                'fraud_cases': 25,
                'total_billing': 5000000.0,
                'potential_savings': 750000.0,
                'anomaly_rate': 0.15,
                'fraud_rate': 0.025
            }
            
            return {
                'title': 'Anomaly Detection Summary Report',
                'period': f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                'summary': summary,
                'sections': [
                    {
                        'title': 'Executive Summary',
                        'content': f"During the reporting period, {summary['total_claims']} claims were analyzed, "
                                 f"resulting in {summary['anomalies_detected']} anomalies detected and "
                                 f"{summary['fraud_cases']} confirmed fraud cases."
                    },
                    {
                        'title': 'Key Metrics',
                        'content': f"Anomaly Rate: {summary['anomaly_rate']:.2%}, "
                                 f"Fraud Rate: {summary['fraud_rate']:.2%}, "
                                 f"Potential Savings: ${summary['potential_savings']:,.2f}"
                    }
                ]
            }
            
        except Exception as e:
            logger.error(f"Error generating anomaly summary report: {e}")
            return {}
    
    async def _generate_fraud_analysis_report(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        filters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate fraud analysis report"""
        try:
            # Sample fraud analysis data
            fraud_analysis = {
                'fraud_types': [
                    {'type': 'Billing Inflation', 'count': 10, 'amount': 150000},
                    {'type': 'Duplicate Claims', 'count': 8, 'amount': 120000},
                    {'type': 'False Diagnoses', 'count': 5, 'amount': 75000},
                    {'type': 'Unnecessary Procedures', 'count': 2, 'amount': 50000}
                ],
                'top_fraudulent_providers': [
                    {'provider_id': 'P001', 'name': 'Dr. Smith', 'fraud_count': 5, 'amount': 100000},
                    {'provider_id': 'P002', 'name': 'Dr. Johnson', 'fraud_count': 3, 'amount': 75000}
                ],
                'geographic_distribution': [
                    {'state': 'CA', 'fraud_count': 8, 'amount': 200000},
                    {'state': 'NY', 'fraud_count': 6, 'amount': 150000},
                    {'state': 'TX', 'fraud_count': 4, 'amount': 100000}
                ]
            }
            
            return {
                'title': 'Fraud Analysis Report',
                'period': f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                'summary': fraud_analysis,
                'sections': [
                    {
                        'title': 'Fraud Type Analysis',
                        'content': 'Breakdown of fraud types and their financial impact'
                    },
                    {
                        'title': 'Provider Risk Assessment',
                        'content': 'Top providers with highest fraud risk'
                    },
                    {
                        'title': 'Geographic Distribution',
                        'content': 'Fraud distribution across different regions'
                    }
                ]
            }
            
        except Exception as e:
            logger.error(f"Error generating fraud analysis report: {e}")
            return {}
    
    async def _generate_provider_risk_report(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        filters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate provider risk report"""
        try:
            # Sample provider risk data
            provider_risk = {
                'high_risk_providers': [
                    {'provider_id': 'P001', 'name': 'Dr. Smith', 'risk_score': 0.85, 'claims_count': 150},
                    {'provider_id': 'P002', 'name': 'Dr. Johnson', 'risk_score': 0.78, 'claims_count': 120}
                ],
                'risk_factors': [
                    {'factor': 'High billing amounts', 'count': 25},
                    {'factor': 'Unusual diagnosis patterns', 'count': 18},
                    {'factor': 'Frequent duplicate claims', 'count': 12}
                ],
                'recommendations': [
                    'Implement additional review for high-risk providers',
                    'Increase monitoring frequency for flagged providers',
                    'Consider provider education programs'
                ]
            }
            
            return {
                'title': 'Provider Risk Assessment Report',
                'period': f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                'summary': provider_risk,
                'sections': [
                    {
                        'title': 'High-Risk Providers',
                        'content': 'Providers with elevated fraud risk scores'
                    },
                    {
                        'title': 'Risk Factor Analysis',
                        'content': 'Common risk factors identified in provider behavior'
                    },
                    {
                        'title': 'Recommendations',
                        'content': 'Suggested actions to mitigate provider risk'
                    }
                ]
            }
            
        except Exception as e:
            logger.error(f"Error generating provider risk report: {e}")
            return {}
    
    async def _generate_comprehensive_report(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        filters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate comprehensive report combining all analysis types"""
        try:
            # Combine all report types
            anomaly_summary = await self._generate_anomaly_summary_report(
                user_id, start_date, end_date, filters
            )
            fraud_analysis = await self._generate_fraud_analysis_report(
                user_id, start_date, end_date, filters
            )
            provider_risk = await self._generate_provider_risk_report(
                user_id, start_date, end_date, filters
            )
            
            return {
                'title': 'Comprehensive Medical Claims Analysis Report',
                'period': f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                'summary': {
                    'anomaly_summary': anomaly_summary.get('summary', {}),
                    'fraud_analysis': fraud_analysis.get('summary', {}),
                    'provider_risk': provider_risk.get('summary', {})
                },
                'sections': [
                    {
                        'title': 'Executive Summary',
                        'content': 'Overview of all analysis results'
                    },
                    {
                        'title': 'Anomaly Detection Results',
                        'content': anomaly_summary.get('sections', [])
                    },
                    {
                        'title': 'Fraud Analysis',
                        'content': fraud_analysis.get('sections', [])
                    },
                    {
                        'title': 'Provider Risk Assessment',
                        'content': provider_risk.get('sections', [])
                    }
                ]
            }
            
        except Exception as e:
            logger.error(f"Error generating comprehensive report: {e}")
            return {}
    
    async def _generate_pdf_report(self, report_id: str, report_data: Dict[str, Any]) -> str:
        """Generate PDF report from data"""
        try:
            file_path = os.path.join(self.reports_dir, f"{report_id}.pdf")
            
            # Create PDF document
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Add title
            title = Paragraph(report_data.get('title', 'Report'), styles['Title'])
            story.append(title)
            story.append(Spacer(1, 12))
            
            # Add period
            period = Paragraph(f"Period: {report_data.get('period', 'N/A')}", styles['Normal'])
            story.append(period)
            story.append(Spacer(1, 12))
            
            # Add sections
            for section in report_data.get('sections', []):
                section_title = Paragraph(section.get('title', ''), styles['Heading2'])
                story.append(section_title)
                
                section_content = Paragraph(section.get('content', ''), styles['Normal'])
                story.append(section_content)
                story.append(Spacer(1, 12))
            
            # Add summary table if available
            summary = report_data.get('summary', {})
            if summary:
                story.append(Paragraph("Summary", styles['Heading2']))
                
                # Create summary table
                data = [['Metric', 'Value']]
                for key, value in summary.items():
                    if isinstance(value, (int, float)):
                        data.append([key.replace('_', ' ').title(), f"{value:,.2f}"])
                    else:
                        data.append([key.replace('_', ' ').title(), str(value)])
                
                table = Table(data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 14),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(table)
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"PDF report generated: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            raise
    
    async def download_report(
        self,
        report_id: str,
        format: str,
        user_id: int
    ) -> Optional[str]:
        """Download report in specified format"""
        try:
            # Find report file
            report_file = os.path.join(self.reports_dir, f"{report_id}.pdf")
            
            if not os.path.exists(report_file):
                return None
            
            # Convert to requested format if needed
            if format == "excel":
                excel_file = await self._convert_to_excel(report_file, report_id)
                return excel_file
            elif format == "csv":
                csv_file = await self._convert_to_csv(report_file, report_id)
                return csv_file
            else:
                return report_file
                
        except Exception as e:
            logger.error(f"Error downloading report: {e}")
            return None
    
    async def _convert_to_excel(self, pdf_file: str, report_id: str) -> str:
        """Convert PDF report to Excel format"""
        try:
            excel_file = os.path.join(self.reports_dir, f"{report_id}.xlsx")
            
            # Create sample Excel data
            data = {
                'Metric': ['Total Claims', 'Anomalies Detected', 'Fraud Cases'],
                'Value': [1000, 150, 25]
            }
            
            df = pd.DataFrame(data)
            df.to_excel(excel_file, index=False)
            
            return excel_file
            
        except Exception as e:
            logger.error(f"Error converting to Excel: {e}")
            return pdf_file
    
    async def _convert_to_csv(self, pdf_file: str, report_id: str) -> str:
        """Convert PDF report to CSV format"""
        try:
            csv_file = os.path.join(self.reports_dir, f"{report_id}.csv")
            
            # Create sample CSV data
            data = {
                'Metric': ['Total Claims', 'Anomalies Detected', 'Fraud Cases'],
                'Value': [1000, 150, 25]
            }
            
            df = pd.DataFrame(data)
            df.to_csv(csv_file, index=False)
            
            return csv_file
            
        except Exception as e:
            logger.error(f"Error converting to CSV: {e}")
            return pdf_file
    
    async def list_reports(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 50,
        report_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List reports for user"""
        try:
            # This would typically query a database
            # For now, return sample data
            reports = [
                {
                    'report_id': f'report_{user_id}_20240101_120000',
                    'report_type': 'anomaly_summary',
                    'status': 'completed',
                    'created_at': '2024-01-01T12:00:00',
                    'file_size': 1024000
                },
                {
                    'report_id': f'report_{user_id}_20240102_130000',
                    'report_type': 'fraud_analysis',
                    'status': 'completed',
                    'created_at': '2024-01-02T13:00:00',
                    'file_size': 2048000
                }
            ]
            
            return reports[skip:skip + limit]
            
        except Exception as e:
            logger.error(f"Error listing reports: {e}")
            return []
    
    async def get_report_details(self, report_id: str, user_id: int) -> Optional[Dict[str, Any]]:
        """Get report details"""
        try:
            # This would typically query a database
            return {
                'report_id': report_id,
                'report_type': 'anomaly_summary',
                'status': 'completed',
                'created_at': '2024-01-01T12:00:00',
                'file_size': 1024000,
                'download_url': f'/api/v1/reports/download/{report_id}'
            }
            
        except Exception as e:
            logger.error(f"Error getting report details: {e}")
            return None
    
    async def delete_report(self, report_id: str, user_id: int) -> bool:
        """Delete a report"""
        try:
            report_file = os.path.join(self.reports_dir, f"{report_id}.pdf")
            
            if os.path.exists(report_file):
                os.remove(report_file)
                logger.info(f"Report deleted: {report_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error deleting report: {e}")
            return False
    
    async def get_dashboard_analytics(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """Get dashboard analytics data"""
        try:
            # Sample analytics data
            return {
                'total_claims': 1000,
                'anomalies_detected': 150,
                'fraud_cases': 25,
                'total_billing': 5000000.0,
                'potential_savings': 750000.0,
                'anomaly_rate': 0.15,
                'fraud_rate': 0.025,
                'trends': [
                    {'date': '2024-01-01', 'anomalies': 10, 'fraud': 2},
                    {'date': '2024-01-02', 'anomalies': 15, 'fraud': 3},
                    {'date': '2024-01-03', 'anomalies': 12, 'fraud': 1}
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting dashboard analytics: {e}")
            return {}
    
    async def get_anomaly_trends(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        granularity: str
    ) -> List[Dict[str, Any]]:
        """Get anomaly trends over time"""
        try:
            # Sample trends data
            trends = []
            current_date = start_date
            
            while current_date <= end_date:
                trends.append({
                    'date': current_date.isoformat(),
                    'anomaly_count': 10 + (current_date.day % 10),
                    'fraud_count': 2 + (current_date.day % 5),
                    'total_claims': 50 + (current_date.day % 20)
                })
                
                if granularity == 'daily':
                    current_date += timedelta(days=1)
                elif granularity == 'weekly':
                    current_date += timedelta(weeks=1)
                else:  # monthly
                    current_date += timedelta(days=30)
            
            return trends
            
        except Exception as e:
            logger.error(f"Error getting anomaly trends: {e}")
            return []
    
    async def get_provider_analytics(self, user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """Get provider analytics data"""
        try:
            # Sample provider analytics
            providers = []
            for i in range(limit):
                providers.append({
                    'provider_id': f'P{i+1:03d}',
                    'name': f'Dr. Provider {i+1}',
                    'total_claims': 100 + i * 10,
                    'flagged_claims': 5 + i,
                    'fraud_rate': 0.05 + i * 0.01,
                    'risk_score': 0.3 + i * 0.05
                })
            
            return providers
            
        except Exception as e:
            logger.error(f"Error getting provider analytics: {e}")
            return []
    
    async def get_geographic_analytics(self, user_id: int) -> List[Dict[str, Any]]:
        """Get geographic analytics data"""
        try:
            # Sample geographic data
            return [
                {'state': 'CA', 'anomaly_count': 50, 'fraud_count': 10, 'risk_score': 0.8},
                {'state': 'NY', 'anomaly_count': 40, 'fraud_count': 8, 'risk_score': 0.7},
                {'state': 'TX', 'anomaly_count': 30, 'fraud_count': 6, 'risk_score': 0.6},
                {'state': 'FL', 'anomaly_count': 25, 'fraud_count': 5, 'risk_score': 0.5}
            ]
            
        except Exception as e:
            logger.error(f"Error getting geographic analytics: {e}")
            return []
    
    async def export_anomalies(
        self,
        user_id: int,
        format: str,
        start_date: datetime,
        end_date: datetime,
        filters: Dict[str, Any]
    ) -> str:
        """Export anomaly data in specified format"""
        try:
            # Create sample anomaly data
            data = {
                'claim_id': [f'C{i+1:06d}' for i in range(100)],
                'anomaly_score': [0.1 + i * 0.01 for i in range(100)],
                'is_anomaly': [i % 10 == 0 for i in range(100)],
                'model_name': ['isolation_forest'] * 100,
                'created_at': [datetime.now().isoformat()] * 100
            }
            
            df = pd.DataFrame(data)
            
            if format == 'csv':
                file_path = os.path.join(self.reports_dir, f"anomalies_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
                df.to_csv(file_path, index=False)
            else:  # excel
                file_path = os.path.join(self.reports_dir, f"anomalies_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
                df.to_excel(file_path, index=False)
            
            return file_path
            
        except Exception as e:
            logger.error(f"Error exporting anomalies: {e}")
            raise

