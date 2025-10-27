import { styled } from '@mui/material/styles';
import { useState } from 'react';
import Button from '@mui/material/Button';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import ProgressNotification from '@/components/progressNotification';
import Constants from '@/constants/constants';
import Config from '@/config/config';
import { makeAuthenticatedRequest } from '@/helper-functions/helperFunction';

const VisuallyHiddenInput = styled('input')({
    clip: 'rect(0 0 0 0)',
    clipPath: 'inset(50%)',
    height: 1,
    overflow: 'hidden',
    position: 'absolute',
    bottom: 0,
    left: 0,
    whiteSpace: 'nowrap',
    width: 1,
  });

export default function Uploader(){
    const [fileName, setFileName] = useState("");
    const [fileUploaded, setFileUploaded] = useState("");
    const [uploaded, setUploaded] = useState(false);
    const [presignedURL, setPresignedURL] = useState("");

    // Fetch presigned URL
    const fetchPresignedURL = (file_name:string) => {
        const baseURL = Config.BASE_API_URL + "/appDataUploadURL/?fileName=" + file_name;
        // const requestOptions = {
        //     method: 'GET',
        //     headers: { 
        //         'Content-Type': 'application/json',
        //         // Authorization: "Bearer " + localStorage.getItem("idToken")
        //     },
        // };
        // fetch(baseURL, requestOptions)
        makeAuthenticatedRequest(baseURL, { method: 'GET' })
        .then(response =>{
            return response.json();
        })
        .then(data =>{  
            setPresignedURL(data);
        })
    };

    // Called when a file is uploaded
    const handleFile = (event:any) => {
        try{
            const file = event.target.files[0];
            setFileUploaded(file);
            setFileName(file.name);
            fetchPresignedURL(file.name);
        }catch{

        }
    };

    // Called upon delete
    const handleDeleteFileUploaded = (event:any) => {
        setFileName("");
    }

    // Called upon submit
    const handleSubmitFileUploaded = (event:any) => {
        const requestOptions = {
            method: 'PUT',
            body: fileUploaded
        };
        console.log(fileUploaded);
        fetch(presignedURL, requestOptions)
        .then(response =>{
            if (response.ok) {
                console.log(response.json);
                return response.json();
            } else {
                throw new Error('Upload failed');
            }
        })
        .then(data =>{    
            
        })
        .catch(error => {
            console.error('Upload error:', error);
            // Don't show success notification on error
        });

        // Show success notification only on successful upload
        setUploaded(true);
        setFileName("");
        
        // Refresh the page after successful upload
        setTimeout(() => {
            window.location.reload();
        }, 2000); // Wait 2 seconds to show the success notification
    }

    return(
        <div>
            <p className="w-5/6">Our records indicate that you are a member of the migration planning team. Therefore, you have access to upload the app migration data spreadsheet.</p>
            <br/>
            <div className="flex flex-row">
                { fileName !== "" ?
                    <>
                        <p className="pl-4 pt-2">{fileName}</p>
                        
                        <Button className="ml-4 mb-4" component="label" variant="contained" color="success" onClick={handleSubmitFileUploaded}>
                            Submit
                        </Button>
                        <Button className="ml-4 mb-4" component="label" variant="contained" color="error" onClick={handleDeleteFileUploaded}>
                            Delete
                        </Button>
                    </>
                    :
                    <>
                        <Button className="ml-4 mb-4" component="label" variant="contained" startIcon={<CloudUploadIcon />}>
                            Upload file
                            <VisuallyHiddenInput type="file" onChange={handleFile} accept=".xlsx"/>
                        </Button>
                    </>
                }

            </div> 

            <ProgressNotification isOpen={uploaded} progressText="Successfully uploaded!" handleClose={() => setUploaded(false)}/>
        </div>
    )
}
