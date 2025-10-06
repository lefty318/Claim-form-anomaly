# Medical Claims Anomaly Detection System

An AI-powered system for detecting fraudulent and anomalous patterns in medical claim data using both supervised and unsupervised machine learning models.

## Features

- **Multi-format Data Processing**: Supports CSV, Excel, PDF, JPEG, PNG files
- **Advanced ML Models**: Isolation Forest, Autoencoders, XGBoost, LightGBM
- **Interactive Dashboard**: Real-time fraud risk scoring and analytics
- **Compliance Ready**: HIPAA/GDPR compliant with secure data handling
- **API Integration**: REST APIs for hospital and insurance systems
- **Comprehensive Reporting**: PDF, Excel, and CSV export capabilities

## System Architecture

### Data Layer
- **PostgreSQL**: Structured claim data storage
- **MongoDB**: Semi-structured/unstructured medical notes
- **Apache Spark**: Large-scale data processing

### AI/ML Layer
- **Python ML Stack**: scikit-learn, TensorFlow, PyTorch
- **NLP Models**: BERT/MedBERT for text analysis
- **Anomaly Detection**: Isolation Forest, One-Class SVM, Autoencoders
- **Supervised Learning**: XGBoost, LightGBM for fraud classification

### Backend Layer
- **FastAPI**: High-performance API framework
- **JWT Authentication**: Secure access control
- **REST/GraphQL APIs**: System integration

### Frontend Layer
- **React.js**: Modern UI framework
- **TailwindCSS**: Styling and responsive design
- **D3.js/Recharts**: Advanced data visualization

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Initialize Databases**
   ```bash
   python scripts/init_db.py
   ```

4. **Start the Application**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Access the Dashboard**
   - Frontend: http://localhost:3000
   - API Documentation: http://localhost:8000/docs

## Project Structure

```
medical-claims-detection/
├── app/
│   ├── api/                 # API endpoints
│   ├── core/               # Core configuration
│   ├── db/                 # Database models and connections
│   ├── ml/                 # Machine learning models
│   ├── services/           # Business logic
│   └── utils/              # Utility functions
├── frontend/               # React.js frontend
├── data/                   # Sample data and uploads
├── models/                 # Trained ML models
├── scripts/                # Database and utility scripts
└── tests/                  # Test files
```

## Security & Compliance

- **HIPAA Compliance**: Encrypted data storage and transmission
- **GDPR Compliance**: Data anonymization and right to deletion
- **Authentication**: JWT-based secure access
- **Audit Logging**: Comprehensive activity tracking

## License

MIT License - see LICENSE file for details
