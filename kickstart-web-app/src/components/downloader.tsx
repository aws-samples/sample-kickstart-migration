"use client"
import { useEffect, useState } from 'react';
import { makeAuthenticatedRequest } from '@/helper-functions/helperFunction';

interface DownloaderConfig{
    apiUrl: string;
    reportName: string;
}

export default function Downloader(props: DownloaderConfig) {  
    const [downloadState, setDownloadState] = useState('Downloading');
    // Fetch accept data from the database
    function triggerReportDownload() {
        const baseURL = props.apiUrl;

        // Fetch presigned URL
        const requestOptions = {
            method: 'GET',
            headers: { 
                'Content-Type': 'application/json',
                Authorization: "Bearer " + localStorage.getItem("idToken")
            }
        };

        // fetch(baseURL, requestOptions)
        makeAuthenticatedRequest(baseURL, { method: 'GET' })
            .then(response =>{
                return response.json();
            })
            .then(data =>{                    
                // Download file
                console.log(data);
                const downloadWindow = window.open(data);
                const handleDownloadCompleted = () => {
                    setDownloadState('Downloaded');
                    downloadWindow?.close();
                };
                downloadWindow?.addEventListener('beforeunload', handleDownloadCompleted);
                
            }
        )
    };

    // using fetch
    useEffect(() => {
        triggerReportDownload();
    }, []);

    return (
        <p className="pb-6 pt-12 pl-20">{downloadState} {props.reportName} Report{downloadState === 'Downloading' ? "..." : "!"}</p>
    )
}
