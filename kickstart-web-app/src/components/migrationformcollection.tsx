"use client"
import Config from '@/config/config';
import MigrationForm from '@/components/migrationform';
import { useState, useEffect } from 'react';
import Constants from '@/constants/constants';

interface MigrationFormCollectionProps {
    dataStoreName: string;
}

export default function MigrationFormCollection(props:MigrationFormCollectionProps){
    const baseURL = Config.BASE_API_URL + "/apps/";
    const migrationsChecked = JSON.parse(localStorage.getItem(props.dataStoreName) || '[]');
    const [migrationInfo, setMigrationInfo] = useState([{ appId: "", migrationStatus : "" }])

    // Fetch accept data from the database
    const fetchAcceptData = () => {
        const requestOptions = {
            method: 'GET',
            headers: { 
                'Content-Type': 'application/json',
                // Authorization: "Bearer " + localStorage.getItem("idToken")
            },
        };
        fetch(baseURL, requestOptions)
        .then(response =>{
        return response.json();
        })
        .then(data =>{
            // DEBUGGING PURPOSES: Print out correctly formatted data in the console
            console.log(data.Items);
            
            // (i) Format the data to be JSON data type
            const acceptInfo = data.Items;

            // (ii) Set default values of form
            setMigrationInfo(acceptInfo);
        })
    };

    // using fetch
    useEffect(() => {
        fetchAcceptData();
    }, []);

    return(
        <>
        {migrationsChecked && migrationsChecked.length !== 0 ?
            migrationsChecked.map((migrationAppId:any) => 
                migrationInfo.filter((info) => info.appId === migrationAppId).map((migration, key) => 
                    <MigrationForm appId={migration.appId} key={key}/> 
                )
            )
            :
            migrationInfo.filter((info) => {props.dataStoreName == "migrationsNeedsAccept" ? info.migrationStatus === Constants.MIGRATION_STATUS_NOT_ACCEPTED : info.migrationStatus !== Constants.MIGRATION_STATUS_NOT_ACCEPTED}).map((migration, key) => 
                <MigrationForm appId={migration.appId} key={key}/> 
            )

        }
        </>
    );
}