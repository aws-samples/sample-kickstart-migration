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
  - `get_next_wave` - Wave planning and capacity management logic

## Migration Wave Management

### Next Wave Logic
The system implements intelligent wave planning to optimize migration capacity and timing:

**Wave Capacity Management**:
- Configurable wave capacity limits via Systems Manager Parameter Store (`/kickstart/wave-capacity`)
- Automatic calculation of available slots in current and future waves
- Load balancing across waves based on application complexity and dependencies

**Next Wave Algorithm**:
1. **Current Wave Assessment**: Evaluate remaining capacity in the active migration wave
2. **Application Prioritization**: Consider application size, complexity, and business priority
3. **Dependency Analysis**: Ensure dependent applications are scheduled appropriately
4. **Resource Optimization**: Balance wave loads to maximize migration efficiency
5. **Timeline Coordination**: Align with business calendars and maintenance windows

**Wave Presentation to Users**:
- **Migration Planners**: See complete wave overview with capacity utilization
- **Application Owners**: Receive wave assignments and timeline notifications
- **Execution Engineers**: Access wave-specific technical planning information

### Automated Scheduling & Notifications

**EventBridge Scheduled Events**:
- **Migration Status Reports**: Automated generation of progress reports
  - Schedule: Configurable via EventBridge rules
  - Function: `migration_status_report` Lambda
  - Output: Excel reports saved to S3 with presigned download URLs

**Email Notification System**:
- **Reminder Emails**: Automated reminders for incomplete application forms
  - Trigger: Scheduled EventBridge events
  - Recipients: Application owners with pending tasks
  - Escalation: Manager notifications for overdue items
  
- **Status Updates**: Progress notifications for key milestones
  - Wave assignments and timeline changes
  - Migration completion confirmations
  - Issue alerts and resolution updates

**Escalation Management**:
- **Manager Notifications**: Automatic escalation for overdue applications
- **SLA Monitoring**: Track response times and completion rates
- **Executive Reporting**: High-level dashboards for leadership visibility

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
- **User Groups & Roles**:
  - `migration-planner` - Upload data, manage process, view all applications
  - `migration-application-owner` - View/edit assigned applications only
  - `migration-execution-engineer` - View application details and forms
- **Access Model**: Admin-only user creation (no self-registration)

## User Personas & Capabilities

### Migration Planner
**Primary Role**: Orchestrate and manage the entire migration process
- **Upload Application Data**: Import Excel files containing application inventory
- **Manage Migration Waves**: Configure wave capacity and planning parameters
- **Generate Reports**: Create migration status reports and download analytics
- **User Management**: Assign applications to owners and engineers
- **Process Oversight**: Monitor progress across all applications and waves

### Migration Application Owner
**Primary Role**: Provide detailed information about assigned applications
- **View Assigned Applications**: Access only applications they own or are responsible for
- **Complete Migration Forms**: Fill out detailed questionnaires about their applications
- **Update Application Status**: Mark applications as ready for migration or provide updates
- **Receive Notifications**: Get email reminders and status updates about their applications
- **Collaborate**: Work with migration engineers on application-specific requirements

### Migration Execution Engineer
**Primary Role**: Execute technical migration activities
- **View Application Portfolio**: Access all applications and their technical details
- **Review Migration Forms**: Examine completed questionnaires and technical requirements
- **Plan Technical Implementation**: Use application data to plan migration strategies
- **Track Progress**: Monitor migration status across applications and waves
- **Generate Technical Reports**: Create detailed technical migration reports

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

### 5. Automated Notifications & Scheduling
```
EventBridge Schedule → Lambda Function → SES Email → Application Owners/Managers
```

### 6. Wave Assignment Process
```
Get Next Wave Request → Wave Capacity Check → Dependency Analysis → Wave Assignment → User Notification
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

### Infrastructure as Code Deployment
- All infrastructure managed through AWS CDK (Python)
- Manual deployment via CDK CLI commands
- CloudFormation stack management
- Environment-specific context configuration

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




