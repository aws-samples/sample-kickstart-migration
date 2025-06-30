# Kickstart Migration

[![Test Coverage: 100%](https://img.shields.io/badge/Test%20Coverage-100%25-brightgreen.svg)](https://github.com/aws-samples/kickstart-migration)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A serverless application built on AWS technologies to accelerate cloud migration planning and execution.

## Overview

Kickstart Migration is a purpose-built serverless application designed to streamline the cloud migration process. It facilitates efficient information gathering from application owners, technical stakeholders, and migration engineers, creating a centralized knowledge repository that accelerates migration velocity.

### Key Features

- **Centralized Migration Planning**: Collect and organize application data in one place
- **Stakeholder Collaboration**: Connect application owners with migration engineers
- **Customizable Question Bank**: Tailor information gathering to your organization's needs
- **Role-Based Access Control**: Secure access management through AWS Cognito
- **Serverless Architecture**: Fully managed, scalable infrastructure

## Architecture

The application is built using:

- **Frontend**: React.js web application
- **Backend**: AWS Lambda functions
- **Authentication**: AWS Cognito
- **Storage**: Amazon DynamoDB and S3
- **API Layer**: Amazon API Gateway
- **Infrastructure as Code**: AWS CDK (Python)

## Prerequisites

- **Node.js**: v14.x or later (latest version recommended)
- **Python**: v3.11 or compatible version
- **AWS CDK CLI**: Installed and configured
- **AWS CLI**: Configured with appropriate credentials
- **AWS Account**: With permissions to deploy resources
- **CDK Bootstrap**: AWS account/region bootstrapped for CDK deployment

## Deployment Guide

### Step 1: Prepare Your Environment

1. Clone the repository
   ```bash
   git clone https://github.com/aws-samples/sample-kickstart-migration.git
   cd sample-kickstart-migration
   ```

2. Update AWS account ID and region in `cdk.json`
   ```json
   "dev": {
     "account": "YOUR_ACCOUNT_ID",
     "region": "us-east-1"
   }
   ```

### Step 2: Deploy Backend Infrastructure

1. Install Python dependencies
   ```bash
   pip install -r requirements.txt
   ```

2. Synthesize CloudFormation template
   ```bash
   cdk synth
   ```

3. Bootstrap your AWS environment (if not already done)
   ```bash
   cdk bootstrap
   ```

4. Deploy the CDK stacks
   ```bash
   cdk deploy --all
   ```

### Step 3: Configure and Deploy Frontend

1. Note the CloudFormation outputs:
   - `UserPoolClientId`
   - `UserPoolId`
   - `ApiHostUrl`
   - `CloudFrontDistributionId`
   - `KickStartWebsiteBucketName`

2. Update frontend configuration:
   ```bash
   cd kickstart-web-app
   ```

3. Edit `.env-cmdrc` with the values from CloudFormation outputs:
   ```json
   {
     "dev": {
       "API_GW_BASE_URL": "YOUR_API_GATEWAY_URL",
       "COGNITO_REDIRECT_URL": "YOUR_CLOUDFRONT_URL",
       "USER_POOL_ID": "YOUR_USER_POOL_ID",
       "USER_POOL_WEB_CLIENT_ID": "YOUR_CLIENT_ID",
       "REGION": "YOUR_REGION"
     }
   }
   ```

4. Update Cognito configuration in:
   - `src/components/signin.tsx`
   - `src/store/authSlice.tsx`

5. Build and deploy the frontend:
   ```bash
   npm run build:dev    # Add npm i step above this line
   cd dist
   aws s3 cp . s3://YOUR_S3_BUCKET_NAME --recursive #We need to mention that this is bucket with name containing "website"
   ```

6. Create CloudFront invalidation to refresh the distribution 
 
Explain that only replace the ApiHostUrl not the "dev" in env-cmdrc.
We need to mention to get the CF distribution id from CF. It is not in the Cloudformation.   
We need to elaborate Cloudfront invalidation step.
Go to Origin Access under security. Create Control Setting. 
Provide name, Select Sign requests, Select S3.
Go to origin, select origin and lick edit. 
Change Origin access to Origin access control settings (recommended)
Selected newly created Origin access.
If needed run the npm initialize before creation of distribution. 
Update the account ID in cdk.json.
### Step 4: User Setup

1. Access the application at your CloudFront URL
2. Create a new user account
3. In AWS Console, navigate to Cognito and add the user to appropriate groups:
   - `migration-planner`: Upload migration data and manage the process
   - `migration-application-owner`: View/edit assigned applications
   - `migration-execution-engineer`: View application forms and details

## Customizing the Question Bank

The application includes a customizable question bank for gathering migration-relevant information. To modify the questions:

1. Edit `kickstart-web-app/src/config/questions.json`
2. Use the following template structure:

```json
{
  "question_type": "text | select | selectWithFollowup | radio-group",
  "question_text": "Your question here",
  "placeholder_text": "Placeholder text for the UI component",
  "isRequired": true | false,
  "question_followUps": [
    {
      "question_type": "text | select",
      "question_text": "Follow-up question text",
      "question_options": ["Option 1", "Option 2", "..."]
    }
  ]
}
```

3. Rebuild and redeploy the frontend after making changes

## Sample Data

Sample migration data is provided in `sample-data/AppMigrationData_AWSKickStart.xlsx` to help you get started.

## Testing

The application includes comprehensive unit tests with 100% code coverage for the infrastructure components:

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests with coverage report
python -m pytest --cov=kickstart tests/unit/
```

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## Security

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for our code of conduct and security policies.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
