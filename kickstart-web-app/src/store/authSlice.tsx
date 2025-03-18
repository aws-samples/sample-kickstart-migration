import { createSlice } from '@reduxjs/toolkit';
import { Auth } from "@aws-amplify/auth";
import { signOut } from 'aws-amplify/auth';
import { Amplify } from '@aws-amplify/core';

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


const localStorageKeys = {
    isAuthenticated: 'isAuthenticated',
    userId: 'userId',
    signedInUser: "signedInUser"
}

// Define a type for the slice state
interface UserState {
    userId: string,
    signedInUser: string,
    isAuthenticated: boolean
}

// Define the initial state using that type
const initialState: UserState = {
    userId: "",
    isAuthenticated: false,
    signedInUser:""
}


export const authSlice = createSlice({
    name: 'user',
    initialState,
    reducers: {
        setInitialState: (state) => {
            state.isAuthenticated = localStorage.getItem(localStorageKeys.isAuthenticated) == "true";
            state.userId = localStorage.getItem(localStorageKeys.userId) || "null";
            state.signedInUser = localStorage.getItem(localStorageKeys.signedInUser) || "null";
        },

        login: (state) => {
            try{
                // SAML CONFIGURATION: Configured for SAML sign in integration
                Auth.federatedSignIn();
                localStorage.setItem(localStorageKeys.isAuthenticated, "true");
            } catch (error) {
                console.log('error signing in', error);
            }
        },

        logout: (state) => {
            try{
                signOut();
                localStorage.clear();
                window.location.replace('/index.html');        // prod
                // window.location.replace('/');                // localhost
            }
            catch (error) {
                console.log(error);
            }
            
        },

    },
});

export const { setInitialState, login, logout } = authSlice.actions;

export default authSlice.reducer;