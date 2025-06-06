"use client"
import { Amplify } from 'aws-amplify';
import { Authenticator } from '@aws-amplify/ui-react';

Amplify.configure({
    Auth: {
        Cognito : {
            // Amazon Cognito User Pool ID
            userPoolId: 'us-east-1_fSAcd6tPu',
        
            // Amazon Cognito Web Client ID (26-char alphanumeric string)
            userPoolClientId: '3hed2sl7ehlk7p87b97lh9ogaa',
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
  