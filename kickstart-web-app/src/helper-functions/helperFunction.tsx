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
