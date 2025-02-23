"use client"
import { Amplify } from 'aws-amplify';
import { Authenticator } from '@aws-amplify/ui-react';

Amplify.configure({
    Auth: {
        Cognito : {
            // Amazon Cognito User Pool ID
            userPoolId: 'us-east-1_svpwj1jzj',
        
            // Amazon Cognito Web Client ID (26-char alphanumeric string)
            userPoolClientId: '6kgbj2e8ecch02pdjgp1cfq1uj',
        }
    }
});

export default function SignIn({
    children,
  }: {
    children: React.ReactNode
  }) {

    return (
        <Authenticator variation="modal" loginMechanisms={['email']} signUpAttributes={['email', 'name']}>
            {children}
        </Authenticator>
    )
  }
  