"use client"
import { Amplify } from 'aws-amplify';
import { Authenticator } from '@aws-amplify/ui-react';

Amplify.configure({
    Auth: {
        Cognito : {
            // Amazon Cognito User Pool ID
            userPoolId: 'us-east-1_Ze0avUnb3',
        
            // Amazon Cognito Web Client ID (26-char alphanumeric string)
            userPoolClientId: '29k8karpfad2oue695cai03l1h',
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
  