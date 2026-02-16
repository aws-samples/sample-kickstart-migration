"use client"
import Constants from '@/constants/constants';
import CardContent from '@mui/material/CardContent';
import Typography from '@mui/material/Typography';
import { useAppSelector, useAppDispatch } from '@/hooks/hooks';
import { useAuthenticator } from '@aws-amplify/ui-react';
import {useState, useLayoutEffect} from 'react';
import DataTable from "@/components/table";
import { fetchAuthSession } from 'aws-amplify/auth';
import { addMigrationNeedsAccept, removeMigrationNeedsAccept, addMigrationViewStatus, removeMigrationViewStatus } from '@/store/tableSlice';
import Uploader from "@/components/uploader";
import Searchbar from '@/components/searchbar';
import Config from '@/config/config';
import { makeAuthenticatedRequest } from '@/helper-functions/helperFunction';

interface rowInfo{
    appName: string,
    appId: string
    appOwner: string
    migrationWave: string
    Servers: string,
    migrationStatus: string,
    isChecked: boolean,
    isOwner: boolean
}
  
export default function MainPageCard(){
    const { user } = useAuthenticator((context) => [context.user]);
    const email  = user.signInDetails?.loginId;
    
    const dispatch = useAppDispatch();
    // Kickstart personas
    const [isAppOwner, setIsAppOwner] = useState(false);
    const [isMigrationPlanner, setMigrationPlanner] = useState(false);
    const [isMigrationEngineer, setIsMigrationEngineer] = useState(false);

    // table definitions
    const emptyObj : rowInfo[] = [];
    const emptyString : string[] = [];
    const [rowsNeedsAccept, setRowsNeedsAccept] = useState(emptyObj);
    const [rowsViewStatus, setRowsViewStatus] = useState(emptyObj);
    const migrationsCheckedNeedsAccept = useAppSelector((state) => state.migrationTable.migrationsNeedsAccept);
    const migrationsCheckedViewStatus = useAppSelector((state) => state.migrationTable.migrationsViewStatus);
    const [selectedRowsNeedsAccept, setSelectedRowsNeedsAccept] = useState(emptyString);
    const [selectedRowsViewStatus, setSelectedRowsViewStatus] = useState(emptyString);

     // Fetch all signedInUser appData (including delegated apps)
     const fetchTableData = (baseUrl:string, delegateDataURL:string, appDataURL:string) => {
        // (i) Initialization
        const requestOptions = {
            method: 'GET',
            headers: { 
                'Content-Type': 'application/json',
                // Authorization: "Bearer " + localStorage.getItem("idToken")
            },
        };
        let tableInfo:any[] = [];

        // (ii) Fetch app data owned by signedInUser
        // fetch(baseUrl, requestOptions)
        makeAuthenticatedRequest(baseUrl, { method: 'GET' })
        .then(response =>{
            return response.json();
        })
        .then(data =>{
            // DEBUGGING PURPOSES: Print out the data from api call
            // console.log(data.Items);

            // (1) Format the data for the table component
            let appOwnerData = data.Items;
            appOwnerData.map((item:any) =>
                {
                    item.isOwner = true
                    item.isChecked = false
                }
            );
            
            tableInfo = [...tableInfo, ...appOwnerData];

            // DEBUGGING PURPOSES: Prints out what is stored in table so far
            // console.log("Printing table with appOwnerData:");
            // console.log(tableInfo);     
            
            // (2) Set the formattedData to be the new table state
            setRowsNeedsAccept([...rowsNeedsAccept, ...tableInfo.filter((info:any) => info && info.migrationStatus === Constants.MIGRATION_STATUS_NOT_ACCEPTED)]);    
            setRowsViewStatus([...rowsViewStatus, ...tableInfo.filter((info:any) => info && info.migrationStatus !== Constants.MIGRATION_STATUS_NOT_ACCEPTED)]); 
        }).catch(error => console.log(error));

        // (iii) Fetch app data delegated to signedInUser
        // fetch(delegateDataURL, requestOptions)
        makeAuthenticatedRequest(delegateDataURL, { method: 'GET' })
        .then(response =>{
            return response.json();
        })
        .then(data =>{
            // DEBUGGING PURPOSES: Print out the data from api call
            // console.log(data.Items);
            
            // (1) Extract appIds from api call and saves value as queryParameter
            const apps = data.Items.map((item:any) => item.appId).toString();

            // (2) Fetch the appData passing in appIds as a queryParameter to api call
            // fetch(appDataURL + apps, requestOptions)
            makeAuthenticatedRequest(appDataURL + apps, { method: 'GET' })
            .then(response =>{
                return response.json();
            })
            .then(data =>{
                // (1) Format the data for the table component
                let delegatedAppData = data.map((item:any) => item.Items[0]);
                
                delegatedAppData.map((item:any) =>{
                    if (item) {
                        item.isOwner = false;
                        item.isChecked = false;
                    }
                });

                tableInfo = [...tableInfo, ...delegatedAppData];

                // DEBUGGING PURPOSES: Prints out what is stored in table so far
                // console.log("Printing table with delegate user data:");
                // console.log(tableInfo);

                // (2) Set the formattedData to be the new table state
                setRowsNeedsAccept([...rowsNeedsAccept, ...tableInfo.filter((info:any) => info && info.migrationStatus === Constants.MIGRATION_STATUS_NOT_ACCEPTED)]);    
                setRowsViewStatus([...rowsNeedsAccept, ...tableInfo.filter((info:any) => info && info.migrationStatus !== Constants.MIGRATION_STATUS_NOT_ACCEPTED)]);        
            }).catch(error => console.log(error));
        }).catch(error => console.log(error));
    };


    useLayoutEffect(() => {        
        fetchAuthSession().then(session => {
            const group = session.tokens?.accessToken.payload["cognito:groups"] as string[];

            if (group.includes(Constants.MIGRATION_PLANNER_COGNITO_GROUP_NAME)){
                setMigrationPlanner(true);
                localStorage.setItem("isMigrationPlanner", "true");
            }

            if (group.includes(Constants.MIGRATION_ENGINEER_COGNITO_GROUP_NAME)){
                setIsMigrationEngineer(true);
                localStorage.setItem("isMigrationEngineer", "true");
            }

            if (group.includes(Constants.MIGRATION_AO_COGNITO_GROUP_NAME)){
                setIsAppOwner(true);
                localStorage.setItem("isAppOwner", "true");
            }

            // DEBUGGING PURPOSES: Print out cognito groups of signedInUser
            // console.log(group);
        }).catch(error => console.log(error));

        const signedInUserAppDataURL = Config.BASE_API_URL + "/apps/?email=" + email;
        const delegatedAppsURL = Config.BASE_API_URL + "/user/?email=" + email;
        const delegatedUserAppDataURL = Config.BASE_API_URL + "/apps/?appIds=";
        fetchTableData(signedInUserAppDataURL, delegatedAppsURL, delegatedUserAppDataURL);
        
    }, []);
    
    const handleAcceptMigrationPage = (event: unknown) => {
        window.location.replace("/acceptMigration.html");    // prod
        // window.location.replace("/acceptMigration");            // localhost
        localStorage.setItem("migrationsNeedsAccept", JSON.stringify(migrationsCheckedNeedsAccept));
        localStorage.setItem("searchView", "false");
    };

    const handleViewMigrationsPage = (event: unknown) => {
        window.location.replace("/viewStatus.html");    // prod
        // window.location.replace("/viewStatus");            // localhost
        localStorage.setItem("migrationsViewStatus", JSON.stringify(migrationsCheckedViewStatus));
        localStorage.setItem("searchView", "false");
    };

    const handleCheckedNeedsAccept = (value: rowInfo) => {
        const currentIndex = rowsNeedsAccept.indexOf(value);
        const currentCheckStatus = value.isChecked;
        const updatedRows = [...rowsNeedsAccept];
        const updatedSelectedRows = [...selectedRowsNeedsAccept];
        
        // Controls checked state of each row in table
        updatedRows.splice(currentIndex, 1, {
            ...value,
            isChecked: !currentCheckStatus
        }) 
        setRowsNeedsAccept(updatedRows);
        
        // Adds selected rows to an array for form fetching
        if (!currentCheckStatus === true){
            updatedSelectedRows.push(value.appId);
            dispatch(addMigrationNeedsAccept(value.appId));
        }else{
            updatedSelectedRows.splice(updatedSelectedRows.indexOf(value.appId), 1);
            dispatch(removeMigrationNeedsAccept(value.appId));    
        }

        // DEBUGGING PURPOSES: Print out state of migrations checked that need acceptance
        // console.log(migrationsCheckedNeedsAccept);

        setSelectedRowsNeedsAccept(updatedSelectedRows);
    };

    const handleCheckedViewStatus = (value: rowInfo) => {
        const currentIndex = rowsViewStatus.indexOf(value);
        const currentCheckStatus = value.isChecked;
        const updatedRows = [...rowsViewStatus];
        const updatedSelectedRows = [...selectedRowsViewStatus];
        
        // Controls checked state of each row in table
        updatedRows.splice(currentIndex, 1, {
            ...value,
            isChecked: !currentCheckStatus
        }) 
        setRowsViewStatus(updatedRows);
        
        // Adds selected rows to an array for form fetching
        if (!currentCheckStatus === true){
            updatedSelectedRows.push(value.appId);
            dispatch(addMigrationViewStatus(value.appId));
        }else{
            updatedSelectedRows.splice(updatedSelectedRows.indexOf(value.appId), 1);
            dispatch(removeMigrationViewStatus(value.appId));
        }
        setSelectedRowsViewStatus(updatedSelectedRows);
    };

    return(
        <>
            <CardContent className="bg-light-grey">
                <span className="flex flex-row justify-between px-4">
                    <div className="flex flex-row">
                        <Typography variant="h5" className="pt-4 pr-2">KickStart Migration</Typography>
                    </div>
                </span>
            </CardContent>
            <CardContent className="ml-4">
                <Typography variant="h6" className="pt-4 pb-4">Welcome, <b>{email}</b>!</Typography>
                <p>KickStart is a tool that helps accelerate the scheduling and collection of application specific information required to migrate on-premises workloads to the AWS cloud. We have three user personas that use the application: </p>
                <br/>
                <p> 
                    (1) <b>Migration Planning Team</b>: uploads app migration data spreadsheet.
                    <br/>
                    (2) <b>Application Owners</b>: can use the tool to input application specifics and then accept/decline the migration of their applications for the assigned migration wave.
                    <br/>
                    (3) <b>Migration Engineer Team</b>: can view the application form specifics that the application owner fills in.
                    <br/> 
                </p>
                <br/>
                <br/>
                <hr/>
                
                { isMigrationPlanner ?
                    <>
                        <br/>
                        <Uploader />
                        <br/>
                        <br/>
                        <hr/>
                    </>
                    :
                    <></>
                }
            
                { isMigrationEngineer ?
                    <>
                        <p className="pt-8">Our records indicate that you are a member of the migration engineer team. Use the following search bar to look for your App ID(s) separated by a comma and space:</p>
                        <p className="italic">(Ex. APP0000001, APP0000002, etc.)</p>
                        <br/>
                        <Searchbar 
                            placeholderText="Enter App ID(s) separated by a comma and space" 
                            value=''
                            css="w-2/3 bg-white pt-4 pb-4 pl-4"
                        />
                        
                    </>
                    :
                    <></>
                }
                </CardContent>
            
            <br/>
            { isAppOwner ?
                <>
                    {rowsNeedsAccept.length === 0  && rowsViewStatus.length === 0 ?
                        <p className="pl-4 mb-8">You have no migrations pending acceptance at this time.</p>
                        : <></>
                    }
                    {rowsNeedsAccept.length !== 0 ?
                        <DataTable title="Migrations Pending Acceptance" buttonText="Accept Migrations" handleBtnClick={handleAcceptMigrationPage} rows={rowsNeedsAccept} handleChecked={handleCheckedNeedsAccept} hasMultiStepper={true} hasDelegation={true}/>
                        : <></>
                    }
                    {rowsViewStatus.length !== 0 ?
                        <DataTable title="Migrations Accepted/Declined" buttonText="View Application Data" handleBtnClick={handleViewMigrationsPage} rows={rowsViewStatus} handleChecked={handleCheckedViewStatus}/>
                        : <></>
                    }
                </>
                : <></>
            }
        </>
    );
}