# KickStart Migration - System Overview

## Architecture Overview

KickStart Migration is a serverless web application built on AWS that facilitates cloud migration planning by connecting application owners, migration engineers, and planning teams. The system uses a modern serverless architecture with clear separation between frontend, backend, and infrastructure components.

## High-Level Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────┐
│   End Users     │    │   CloudFront     │    │    S3 Website       │
│                 │◄──►│   Distribution   │◄──►│    Bucket           │
│ (Web Browser)   │    │                  │    │                     │
└─────────────────┘    └──────────────────┘    └─────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        API Gateway                                  │
│                     (REST API Endpoints)                           │
└─────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      AWS Lambda Functions                          │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │
│  │   Get Apps  │ │ Ingest Data │ │ User Mgmt   │ │  Reports    │   │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────┐
│   DynamoDB      │    │   S3 Buckets     │    │   Cognito User      │
│   Tables        │    │   (Data Storage) │    │   Pool              │
└─────────────────┘    └──────────────────┘    └─────────────────────┘
```

## Core Components

### Frontend Layer
- **Technology**: Next.js 14 with React 18 and TypeScript
- **Hosting**: Amazon S3 static website hosting
- **CDN**: Amazon CloudFront distribution for global content delivery
- **State Management**: Redux Toolkit for application state
- **Authentication**: AWS Amplify integration with Cognito
- **UI Framework**: Material-UI (MUI) v5 with Tailwind CSS

### API Layer
- **Service**: Amazon API Gateway (REST API)
- **Authentication**: Cognito User Pool authorizer
- **CORS**: Configured for CloudFront origin
- **Endpoints**: RESTful endpoints for all application operations

### Backend Layer
- **Runtime**: AWS Lambda functions (Python 3.13)
- **Functions**:
  - `get_apps` - Retrieve application listings
  - `get_app_data` - Fetch individual application details
  - `update_apps_data` - Update application information
  - `ingest_app_data` - Process uploaded Excel files
  - `get_app_data_upload_url` - Generate presigned S3 URLs
  - `delegated_user_management` - User access control
  - `reports` - Generate migration reports
  - `email_notifications` - Send email notifications
  - `get_next_wave` - Wave planning logic

### Data Layer
- **Primary Database**: Amazon DynamoDB
  - Application data storage
  - User assignments and permissions
  - Migration wave information
- **File Storage**: Amazon S3
  - Excel file uploads and processing
  - Static website assets
  - Generated reports

### Authentication & Authorization
- **Service**: Amazon Cognito User Pools
- **User Groups**:
  - `migration-planner` - Upload data, manage process
  - `migration-application-owner` - View/edit assigned applications
  - `migration-execution-engineer` - View application details
- **Access Model**: Admin-only user creation (no self-registration)

### Infrastructure as Code
- **Framework**: AWS CDK (Python 3.11)
- **Stacks**:
  - `MIGRATION-KICKSTART-COGNITO-dev` - Authentication infrastructure
  - `MIGRATION-KICKSTART-APP-dev` - Application infrastructure
- **Deployment**: CloudFormation with direct method for large templates

## Data Flow

### 1. User Authentication
```
User → CloudFront → S3 Website → Cognito User Pool → JWT Token
```

### 2. Application Data Upload
```
Excel File → S3 Ingest Bucket → Lambda Trigger → Data Processing → DynamoDB Storage
```

### 3. API Requests
```
Frontend → CloudFront → API Gateway → Cognito Auth → Lambda Function → DynamoDB/S3
```

### 4. Report Generation
```
User Request → Lambda Function → DynamoDB Query → S3 Presigned URL → Report Download
```

## Security Features

### Authentication
- Cognito User Pool with MFA support
- JWT token-based authentication
- Admin-only user creation model

### Authorization
- Role-based access control via Cognito groups
- API Gateway authorizer integration
- Lambda function-level permission checks

### Data Protection
- S3 bucket encryption at rest
- DynamoDB encryption at rest
- HTTPS/TLS encryption in transit
- CORS policies for cross-origin protection

### Input Validation
- Malicious pattern detection in uploaded files
- File type validation for Excel uploads
- SQL injection prevention in DynamoDB queries

## Monitoring & Logging

### CloudWatch Integration
- Lambda function logs and metrics
- API Gateway access logs
- CloudFront distribution logs
- DynamoDB performance metrics

### Error Handling
- Dead Letter Queues for failed Lambda executions
- Comprehensive error logging
- User-friendly error messages in frontend

## Scalability & Performance

### Serverless Architecture Benefits
- Automatic scaling based on demand
- Pay-per-use pricing model
- No server management overhead
- High availability across multiple AZs

### Performance Optimizations
- CloudFront caching for static assets
- DynamoDB Global Secondary Indexes
- Lambda function optimization
- S3 Transfer Acceleration for file uploads

## Development & Deployment

### Local Development
- Python virtual environment for backend
- Node.js/npm for frontend development
- CDK for infrastructure changes
- Environment-specific configurations

### CI/CD Pipeline
- Git-based version control
- CDK deployment automation
- Environment promotion (dev → prod)
- Automated testing integration

### Configuration Management
- Environment variables for Lambda functions
- CDK context for deployment settings
- Frontend environment configuration
- Secrets management via AWS Systems Manager

## Integration Points

### External Services
- Amazon SES for email notifications
- AWS SDK Pandas layer for data processing
- CloudFormation for infrastructure management

### Third-Party Libraries
- React ecosystem (Next.js, Redux, MUI)
- Python data processing libraries
- AWS SDK integrations

## Operational Considerations

### Backup & Recovery
- DynamoDB point-in-time recovery
- S3 versioning for data files
- CloudFormation stack recreation capability

### Cost Optimization
- Serverless pay-per-use model
- S3 lifecycle policies for old data
- CloudFront caching to reduce origin requests
- DynamoDB on-demand billing

### Compliance & Governance
- AWS CloudTrail for audit logging
- IAM roles with least privilege access
- Data residency in specified AWS regions
- GDPR-compliant data handling practices

## Future Enhancements

### Potential Improvements
- Multi-region deployment for disaster recovery
- Advanced analytics and reporting dashboards
- Integration with AWS Migration Hub
- Mobile application support
- Real-time collaboration features

### Scalability Considerations
- Database sharding for large datasets
- CDN optimization for global users
- Microservices decomposition for complex workflows
- Event-driven architecture for better decoupling
