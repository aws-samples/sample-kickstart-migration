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
        <Authenticator 
            variation="modal" 
            loginMechanisms={['email']} 
            signUpAttributes={['email', 'name']} 
            hideSignUp={true}
            components={{
                Header() {
                    return (
                        <div style={{ textAlign: 'center', padding: '20px 0' }}>
                            <h1 style={{ color: '#232F3E', fontSize: '24px', margin: '0' }}>
                                KickStart Migration
                            </h1>
                            <p style={{ color: '#666', fontSize: '14px', margin: '8px 0 0 0' }}>
                                AWS Migration Planning Tool
                            </p>
                        </div>
                    );
                }
            }}
        >
            {children}
        </Authenticator>
    )
  }
  