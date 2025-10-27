import { fetchAuthSession } from 'aws-amplify/auth';

export function ConvertArrayToServerString(servers: string[]){
    let serverString = "[" + servers.shift();
    servers.map((server) =>
        serverString += "," + server
    );
    serverString += "]";
    return serverString;
}

export function ConvertArrayToString(arr: string[], delim: string){
    let string_val = "" + arr.shift();
    if (string_val === "undefined"){
        string_val = "";
    }
    arr.map((entry) =>
        entry !== "undefined" && entry !== "[undefined]"? string_val += delim + entry : string_val
    );
    return string_val;
}

export function getTimeStamp(){
    var date = new Date();  
    return "[" + date.getUTCMonth() 
    + "/" + date.getUTCDate() 
    + "/" + date.getUTCFullYear() 
    + " " + date.getUTCHours()
    + ":" + date.getUTCMinutes() + "]";
}

export async function makeAuthenticatedRequest(url: string, options: RequestInit = {}) {
    try {
        const session = await fetchAuthSession();
        const token = session.tokens?.idToken?.toString();
        
        const authenticatedOptions: RequestInit = {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`,
                ...options.headers,
            },
        };
        
        return fetch(url, authenticatedOptions);
    } catch (error) {
        console.error('Error making authenticated request:', error);
        throw error;
    }
}
