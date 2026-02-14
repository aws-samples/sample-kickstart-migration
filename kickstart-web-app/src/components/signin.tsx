"use client"
import { Amplify } from 'aws-amplify';
import { Authenticator } from '@aws-amplify/ui-react';

Amplify.configure({
    Auth: {
        Cognito : {
            // Amazon Cognito User Pool ID
            userPoolId: 'us-east-1_YpJOSALYd',
        
            // Amazon Cognito Web Client ID (26-char alphanumeric string)
            userPoolClientId: '1vio28h798masokajqdngl2bju',
        }
    }
});

export default function SignIn({
    children,
  }: {
    children: React.ReactNode
  }) {

    return (
        <Authenticator variation="modal" loginMechanisms={['email']} signUpAttributes={['email', 'name']} hideSignUp={true}>
            {children}
        </Authenticator>
    )
  }
  