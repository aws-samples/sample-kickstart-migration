
# AWS Kickstart migration tool

Kickstart Migration is a serverless application built on AWS technologies, specifically tailored to assist migration planning teams in gathering crucial information about applications slated for cloud migration. By facilitating communication between application owners, technical stakeholders, and migration engineers, this tool paves the way for smoother, more efficient cloud transitions, in turn increasing migration velocity.

## Prerequisites

- Node.js (v14.x or later, latet version is recommended)
- AWS CDK CLI installed 
- AWS CLI configured with appropriate credentials
- AWS accounts to deploy the code
- Bootstrap CDK in AWS account/region. (https://docs.aws.amazon.com/cdk/v2/guide/bootstrapping.html)

This serverless tool is built on AWS Cloud Development Kit (CDK) Python (version 3.11). To deploy the tool you should have 

1. Programmatic access to the AWS account where you are planning to deploy the tool. To learn about programmatic access visit https://docs.aws.amazon.com/workspaces-web/latest/adminguide/getting-started-iam-user-access-keys.html
2. Permission to deploy the CDK stack. To learn more, visit https://docs.aws.amazon.com/cdk/v2/guide/permissions.html

## Getting Started

Once you clone the code, before deployment, update the AWS account ID and region in cdk.json file. `"dev": {"account": "", "region": "us-east-1"}`
To deploy, run the following commands from the kickstart-migration directory.

1. Install Python dependencies using command `pip install -r requirements.txt`
2. Change the AWS Account ID and region in the `cdk.json` file on line number 65 to the account and region where CDK stacks should be created.
3. `cdk synth`. Ensure code is sythesize without an error and Cloudformation template is generated successfully. 
4. `cdk bootstrap`. Bootstrap will make the AWS account ready for CDK deployment.
5. `cdk deploy --all`. This command will deploy two cloudformation stacks. One for an application and another for AWS Cognito. Cognito is used by the application to authenticate the user.

## Deployment Steps

Note: These deployment steps are for development environment.

Login to the AWS console in the AWS account with the deployment. Navigate to CloudFormation template's outputs, take note of `UserPoolClientId`, `UserPoolId`, `ApiHostUrl`, `CloudFrontDistributionId` and `KickStartWebsiteBucketName`. 

Then, navigate to kickstart-web-app directory and run following:
1. Replace `API_GW_BASE_URL` (only URL, do not replace "/dev"), `COGNITO_REDIRECT_URL` (cloudfront distribution url), `USER_POOL_ID`, `USER_POOL_WEB_CLIENT_ID`, `REGION` in `.env-cmdrc` file. All this information should be available in the CloudFormation template's output which was deployed in the previous step. 
2. Replace the userPoolId and userPoolClientId in `kickstart-web-app/src/components/signin.tsx` and `kickstart-web-app/src/store/authSlice.tsx` with the "User pool ID" and "Client ID" from Cognito. Value for userPoolId and userPoolClientId is available in the CloudFormation template's output which was deployed in the previous step.
3. Change directory to kickstart-web-app. `cd kickstart-web-app`
4. Run `npm install` to install the packages.
5. `npm run build:dev`. Build the frontend files and ensure there are no errors.
6. `cd dist`. Navigate to the dist folder (where the build files should be)
7. `aws s3 cp . s3://<s3_bucket_name>  --recursive`. Copies build files to the s3 static website folder. Name of the S3 bucket is available in the CloudFormation template's output which was deployed in the previous step.

Next, navigate back to the AWS console.
1. Navigate to CloudFront in the AWS console. Click on kickstart distribution. Click on invalidations tab and create invalidation.
2. Open <cloudfront_distribution_url>/index.html (check CloudFront for the URL) in your browser to see the web application.
3. Create an account and sign in.
4. Navigate back to Cognito in the AWS console. Click on the kickstart user pool and you should see the new user listed under "Users." Click on the Groups tab and add the user to the group(s) you would like to enable access for.  
    a. To be added as a member of the Migration Planning Team to upload app migration data, please add the user to migration-planner group.  
    b. To be added as an Application Owner to view/edit assigned applications, please add the user to migration-application-owner group.  
    c. To be added as a member of the Migration Engineer Team to view application forms, please add the user to migration-execution-engineer group.  
5. Sign out and sign back into the AWS KickStart web app and you should see the new updates.

Note: You can find sample data to upload to the KickStart tool under `sample-data/AppMigrationData_AWSKickStart.xlsx`. If you upload this file data should be visible in DynamoDb table after one or two minutes of processing. If your email address is not in the sample data, you cannot see the sample applications. If upload does not work on first time, please try to upload the file one more time. 

## Template for editing question bank in questions.json file

This tool has list of questions which can be answered by the application owners and can be consumed by the migration planning team. These questions can be customized as per the customer’s need. Here is a template that developer can use to edit the question bank in AWS KickStart. List of questions is located at kickstart-migration/kickstart-web-app/src/config/questions.json

```
{
    "question_type": "text" | "select" | "selectWithFollowup" | "radio-group",
    "question_text": "enter question text here,
    "placeholder_text" : "enter placeholder text for the ui component here",
    "isRequired" : true | false
    (optional parameter, for selectWithFollowup questions) 
    "question_followUps" : [
        {
            "question_type" : "text" | "select", 
            "question_text" : "enter followup question text here"
            (optional parameter, for select followup questions) 
            "question_options": ["Option 1", "Option 2", ...]
        }, 
        ...
    ],   
}
```
