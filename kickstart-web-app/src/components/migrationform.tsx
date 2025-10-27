"use client"
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import Typography from '@mui/material/Typography';
import Form from "@/components/form";
import SimpleStepper from "@/components/simplestepper";
import Accordion from '@mui/material/Accordion';
import AccordionSummary from '@mui/material/AccordionSummary';
import AccordionDetails from '@mui/material/AccordionDetails';
import ArrowDropDownIcon from '@mui/icons-material/ArrowDropDown';
import TextField from '@mui/material/TextField';
import Select, { SelectChangeEvent } from '@mui/material/Select';
import MenuItem from '@mui/material/MenuItem';
import ProgressNotification from '@/components/progressNotification';
import Chip from '@mui/material/Chip';
import DeclineMigrationStepper from '@/components/custom/declinemigrationstepper';
import MigrationEngineerForm from "@/components/migrationengineerform";
import List from '@/components/list';
import Config from '@/config/config';
import Constants from '@/constants/constants';
import Questions from "@/config/questions.json";
import { ConvertArrayToServerString, ConvertArrayToString } from '@/helper-functions/helperFunction';
import { useState, useEffect, ChangeEvent } from 'react';
import { makeAuthenticatedRequest } from '@/helper-functions/helperFunction';

interface FormInfo {
    appId: string;
}

interface FollowUpQuestions {
    question_text: string;
    question_type: string;
    question_options?: string[]
    nested_question_text?: string
}

interface FormQuestions {
    question_type: string,
    question_text: string,
    question_options?: string[],
    placeholder_text?: string,
    question_followUps? : FollowUpQuestions[],
    infobox_title?: string,
    infobox_text?: string,
}

const initialState = {
        comments : '',
        commentsUI : '',
        accountNumber: '',
        regionHosted: '',
        appLink: '',
        appDocLink: '',
        acceptAppDowntime: '',
        timeForTesting: '',
        hasLoadBalancer: '',
        nameHostOrIP: '',
        SSLTLSTermination: '',
        hasDB: '',
        dbManager: '',
        hasFileShares: '',
        storageProtocol: '',
        hasEmbeddedSpecifics: '',
        embeddedSpecifics: '',
        hasNonStandardPortsProtocol: '',
        nonStandardPortsProtocol: '',
        disasterRecoveryEnabled: '',
        applicationRTORPO: '',
    }

export default function MigrationForm(props: FormInfo){
    // Form state
    const [open, setOpen] = useState(false);
    const [formValidationState, setFormValidationState] = useState("");
    const [isReadOnlyView, setIsReadOnlyView] = useState(localStorage.getItem("searchView") == "true");
    const [originalState, setOriginalState] = useState(initialState);
    const [commentsUI, setCommentsUI ] = useState('');
    const [isModified, setIsModified ] = useState(false);
    const [isMigrationEngineerView, setIsMigrationEngineerView] = useState(localStorage.getItem("searchView") == "true" && localStorage.getItem("isMigrationEngineer") == "true");

    // Form display information
    const [appOwner, setAppOwner] = useState('');
    const [appName, setAppName] = useState('');
    const [appEnv, setAppEnv] = useState('');
    const [migrationWave, setMigrationWave] = useState('');
    const [migrationStatus, setMigrationStatus] = useState('');
    const [accountNumber, setAccountNumber] = useState('');
    const [declineReason, setDeclineReason] = useState('');

    // Form input information
    const [serverInfo, setServerInfo] = useState(['']);
    const [regionHosted, setRegionHosted] = useState<string[]>([]);
    const [appLink, setAppLink] = useState('');
    const [appDocLink, setAppDocLink] = useState('');
    const [acceptAppDowntime, setAcceptAppDowntime] = useState('');
    const [timeForTesting, setTimeForTesting] = useState('');
    const [hasLoadBalancer, setHasLoadBalancer] = useState('');
    const [nameHostOrIP, setNameHostOrIP] = useState('');
    const [SSLTLSTermination, setSSLTLSTermination] = useState(''); 
    const [hasDB, setHasDB] = useState('');
    const [dbManager, setDBManager] = useState('');
    const [hasFileShares, setHasFileShares] = useState('');
    const [storageProtocol, setStorageProtocol] = useState('');
    const [hasEmbeddedSpecifics, setHasEmbeddedSpecifics] = useState('');
    const [embeddedSpecifics, setEmbeddedSpecifics] = useState('');
    const [hasNonStandardPortsProtocol, setHasNonStandardsPortsProtocol] = useState('');
    const [nonStandardPortsProtocol, setNonStandardsPortsProtocol] = useState('');
    const [disasterRecoveryEnabled, setDisasterRecoveryEnabled] = useState('');
    const [applicationRTORPO, setApplicationRTORPO] = useState('');

    const appId = props.appId;
    const baseURL = Config.BASE_API_URL + "/apps/" + appId;

    // Question text
    const questions: FormQuestions[] = Questions;

    

    // Fetch accept data from the database
    const fetchAcceptData = () => {
        const requestOptions = {
            method: 'GET',
            headers: { 
                'Content-Type': 'application/json',
                // Authorization: "Bearer " + localStorage.getItem("idToken")
            },
        };
        // fetch(baseURL, requestOptions)
        makeAuthenticatedRequest(baseURL, { method: 'GET' })
        .then(response =>{
        return response.json();
        })
        .then(data =>{
            // DEBUGGING PURPOSES: Print out data from api call
            // console.log(data.Item);
            
            // (i) Format the data to be JSON data type
            const acceptInfo = data.Item;
            setOriginalState(acceptInfo);

            // (ii) Set default values of form
            setAppOwner(acceptInfo.appOwner);
            setAppName(acceptInfo.appName);
            setAppEnv(acceptInfo.Environment);
            setMigrationWave(acceptInfo.migrationWave.split(" Wave")[0]);
            setMigrationStatus(acceptInfo.migrationStatus);

            setServerInfo(
                acceptInfo.serverInfo === undefined ? 
                acceptInfo.Servers.substring(1, acceptInfo.Servers.length-1).split(",").map((server:string) => {
                    return server + ">true";
                })
                :
                acceptInfo.serverInfo.substring(1, acceptInfo.serverInfo.length-1).split(",")
            );

            setCommentsUI(acceptInfo.commentsUI);
            setAccountNumber(acceptInfo.accountNumber);
            setRegionHosted(acceptInfo.regionHosted.split(","));  
            setAppLink(acceptInfo.appLink);
            setAppDocLink(acceptInfo.appDocLink);
            setAcceptAppDowntime(acceptInfo.acceptAppDowntime);
            setTimeForTesting(acceptInfo.timeForTesting);
            setHasLoadBalancer(acceptInfo.hasLoadBalancer);
            setNameHostOrIP(acceptInfo.nameHostOrIP);
            setSSLTLSTermination(acceptInfo.SSLTLSTermination);
            setHasDB(acceptInfo.hasDB);
            setDBManager(acceptInfo.dbManager ? acceptInfo.dbManager : "TS");
            setHasFileShares(acceptInfo.hasFileShares);
            setStorageProtocol(acceptInfo.storageProtocol);
            setHasEmbeddedSpecifics(acceptInfo.hasEmbeddedSpecifics);
            setEmbeddedSpecifics(acceptInfo.embeddedSpecifics);
            setHasNonStandardsPortsProtocol(acceptInfo.hasNonStandardPortsProtocol);
            setNonStandardsPortsProtocol(acceptInfo.nonStandardPortsProtocol);
            setDisasterRecoveryEnabled(acceptInfo.disasterRecoveryEnabled);
            setApplicationRTORPO(acceptInfo.applicationRTORPO);

            // (iii) Set isReadOnlyView variable
            setIsReadOnlyView((acceptInfo.migrationStatus !== Constants.MIGRATION_STATUS_NOT_ACCEPTED) || (localStorage.getItem("searchView") == "true"));            
            setDeclineReason(acceptInfo.declineReason); 
            setIsModified(acceptInfo.isModified);           
        })
    };

    // Fetch accept data from the database
    // const fetchNextAvailableWave = () => {
    //     const fetchURL = baseURL + "/nextWave";
    //     const requestOptions = {
    //         method: 'GET',
    //         headers: { 
    //             'Content-Type': 'application/json',
    //             // Authorization: "Bearer " + localStorage.getItem("idToken")
    //         },
    //     };
    //     fetch(fetchURL, requestOptions)
    //     .then(response =>{
    //         return response.json();
    //     })
    //     .then(data =>{    
    //         console.log(data);

    //         // (i) Fetch comments
    //         setNewMigrationWave(data.alternate_wave.split("-")[0] + " - " + data.alternate_wave.split("-")[1].trim().split(" ")[0] +  " " + data.alternate_wave.split(", ")[1]);
    //     })
    // };

    // using fetch
    useEffect(() => {
        fetchAcceptData();
        // fetchNextAvailableWave();
    }, []);

    const handleCheckedServer = (server: string, isChecked: boolean) => {
        const currentIndex = serverInfo.indexOf(server);
        const updatedServerList = [...serverInfo];

        // Controls checked state of each row in server list
        updatedServerList.splice(currentIndex, 1, server.split(">")[0] + ">" + isChecked);
        setServerInfo(updatedServerList);
    };

    const handleSelectedReason = (server: string, value: any) => {
        const currentIndex = serverInfo.indexOf(server);
        const updatedServerList = [...serverInfo];

        // Controls checked state of each row in server list
        updatedServerList.splice(currentIndex, 1, server.split(">")[0] + ">" + server.split(">")[1] + ">" + value);
        setServerInfo(updatedServerList);
    };

    const handleSpecificComment = (server: string, value: any) => {
        const currentIndex = serverInfo.indexOf(server);
        const updatedServerList = [...serverInfo];

        // Controls checked state of each row in server list
        updatedServerList.splice(currentIndex, 1, server.split(">")[0] + ">" + server.split(">")[1] + ">" + server.split(">")[2] + ">" + value);
        setServerInfo(updatedServerList);
    };


    const handleAccountNumber = (event: ChangeEvent<HTMLInputElement>) => {
        setAccountNumber(event.target.value);
    };

    const handleRegionHosted = (event: SelectChangeEvent<typeof regionHosted>) => {
        const {
            target: { value },
        } = event;
        setRegionHosted(typeof value === 'string' ? value.split(',') : value);
    };

    const handleFormDefault  = (event: any) => {
        event.preventDefault();
    }

    const handleAppLink = (event: SelectChangeEvent) => {
        setAppLink(event.target.value);
    };

    const handleAppDocLink = (event: SelectChangeEvent) => {
        setAppDocLink(event.target.value);
    };

    const handleAcceptAppDowntime = (event: SelectChangeEvent) => {
        setAcceptAppDowntime(event.target.value);
    };

    const handleTimeForTesting = (event: SelectChangeEvent) => {
        setTimeForTesting(event.target.value);
    };

    const handleLoadBalancer = (event: SelectChangeEvent) => {
        setHasLoadBalancer(event.target.value);
    };

    const handleNameHostOrIP = (event: SelectChangeEvent) => {
        setNameHostOrIP(event.target.value);
    };

    const handleSSLTLSTermination = (event: SelectChangeEvent) => {
        setSSLTLSTermination(event.target.value);
    };

    const handleDB = (event: SelectChangeEvent) => {
        setHasDB(event.target.value);
    };

    const handleDBManager = (event: SelectChangeEvent) => {
        setDBManager(event.target.value);
    };

    const handleFileShares = (event: SelectChangeEvent) => {
        setHasFileShares(event.target.value);
    };

    const handleStorageProtocol = (event: SelectChangeEvent) => {
        setStorageProtocol(event.target.value);
    };

    const handleHasEmbeddedSpecific = (event: SelectChangeEvent) => {
        setHasEmbeddedSpecifics(event.target.value);
    };

    const handleEmbeddedSpecific = (event: SelectChangeEvent) => {
        setEmbeddedSpecifics(event.target.value);
    };

    const handleHasSpecificPorts = (event: SelectChangeEvent) => {
        setHasNonStandardsPortsProtocol(event.target.value);
    };

    const handleSpecificPorts = (event: SelectChangeEvent) => {
        setNonStandardsPortsProtocol(event.target.value);
    };

    const handleDisasterRecoveryEnabled = (event: SelectChangeEvent) => {
        setDisasterRecoveryEnabled(event.target.value);
    };

    const handleApplicationRTORPO = (event: SelectChangeEvent) => {
        setApplicationRTORPO(event.target.value);
    };

    const validateServerList = () =>{
        for(const server of serverInfo){
            if(server.split(">")[1] === "false" && server.split(">").length < 4){
                return false;
            }
        }
        return true; 
    }

    const handleFormValidation = () => {
        const checkServerList = validateServerList();
        if(
            checkServerList
            && accountNumber !== '' 
            && ConvertArrayToString([...regionHosted], ",") !== ""
            && regionHosted !== null
            && acceptAppDowntime !== ''  
            && timeForTesting !== '' 
            && (hasLoadBalancer === 'No' || hasLoadBalancer === `I don't know` || (hasLoadBalancer === 'Yes' && nameHostOrIP !== '' && SSLTLSTermination !== ''))
            && (hasDB === 'No' || hasDB === `I don't know` || (hasDB === 'Yes' && dbManager !== ''))
            && (hasFileShares === 'No' || hasFileShares === `I don't know` || (hasFileShares === 'Yes' && storageProtocol !== ''))
            && (hasEmbeddedSpecifics === 'No' || hasEmbeddedSpecifics === `I don't know` || (hasEmbeddedSpecifics === 'Yes' && embeddedSpecifics !== ''))
            && (hasNonStandardPortsProtocol === 'No' || hasNonStandardPortsProtocol === `I don't know` || (hasNonStandardPortsProtocol === 'Yes' && nonStandardPortsProtocol !== ''))
            && (disasterRecoveryEnabled === 'No' || disasterRecoveryEnabled === `I don't know` || (disasterRecoveryEnabled === 'Yes' && applicationRTORPO !== ''))
        ){
            setFormValidationState("complete");
            return true;
        }else{
            setFormValidationState("incomplete");
            return false;
        }
    };

    // const handleIsModified = () =>{
    //     if(
    //         accountNumber === originalState.accountNumber
    //         && ConvertArrayToString([...regionHosted], ",") === originalState.regionHosted
    //         && acceptAppDowntime === originalState.acceptAppDowntime 
    //         && timeForTesting === originalState.timeForTesting 
    //         && appLink === originalState.appLink 
    //         && appDocLink === originalState.appDocLink 
    //         && hasLoadBalancer === originalState.hasLoadBalancer
    //         && nameHostOrIP === originalState.nameHostOrIP
    //         && SSLTLSTermination === originalState.SSLTLSTermination
    //         && hasDB === originalState.hasDB
    //         && dbManager === originalState.dbManager
    //         && hasFileShares === originalState.hasFileShares
    //         && storageProtocol === originalState.storageProtocol
    //         && embeddedSpecifics === originalState.embeddedSpecifics
    //         && hasNonStandardPortsProtocol === originalState.hasNonStandardPortsProtocol
    //         && nonStandardPortsProtocol === originalState.nonStandardPortsProtocol
    //         && disasterRecoveryEnabled === originalState.disasterRecoveryEnabled
    //         && applicationRTORPO === originalState.applicationRTORPO
    //         && commentsUI === originalState.commentsUI
    //     ){
    //         return false
    //     }
    //     return true
    // };

    const handleUpdateForm = () => {
        // if (handleIsModified()){
        setOpen(true);
        const payload = {
            ...initialState,
            serverInfo: ConvertArrayToServerString([...serverInfo]),
            comments: commentsUI,
            commentsUI: commentsUI,
            accountNumber: accountNumber,
            regionHosted: ConvertArrayToString([...regionHosted], ","),
            appLink: appLink,
            appDocLink: appDocLink,
            acceptAppDowntime: acceptAppDowntime,
            timeForTesting: timeForTesting,
            hasLoadBalancer: hasLoadBalancer,
            nameHostOrIP: hasLoadBalancer === "Yes" ? nameHostOrIP : "",
            SSLTLSTermination: hasLoadBalancer === "Yes" ? SSLTLSTermination : "",
            hasDB: hasDB,
            dbManager: hasDB === "Yes" ? dbManager : "",
            hasFileShares: hasFileShares,
            storageProtocol: hasFileShares === "Yes" ? storageProtocol : "",
            hasEmbeddedSpecifics: hasEmbeddedSpecifics,
            embeddedSpecifics: hasEmbeddedSpecifics === "Yes" ? embeddedSpecifics : "",
            hasNonStandardPortsProtocol: hasNonStandardPortsProtocol,
            nonStandardPortsProtocol: hasNonStandardPortsProtocol === "Yes" ? nonStandardPortsProtocol : "",
            disasterRecoveryEnabled: disasterRecoveryEnabled,
            applicationRTORPO: disasterRecoveryEnabled === "Yes" ? applicationRTORPO : "",
            isModified: true,
            formEditorEmail: localStorage.getItem("signedInUserEmail")
        }
        // setOriginalState(payload)
        const requestOptions = {
            method: 'PUT',
            headers: { 
                'Content-Type': 'application/json',
            //   Authorization: "Bearer " + localStorage.getItem("idToken")
            },
            body: JSON.stringify(payload)
            };
        // fetch(baseURL, requestOptions)
        makeAuthenticatedRequest(baseURL, { method: 'PUT', body: JSON.stringify(payload) })
        .then(response =>{
            return response.json();
        })
        .then(data =>{
            // DEBUGGING PURPOSES: Print out correctly formatted data in the console
            console.log(data);
        })
        // }
      };

    const handleSaveProgress = () => {
        handleUpdateForm();
        setFormValidationState("");
    };

    const validateAcceptMigration = () => {
        handleUpdateForm();
        return handleFormValidation();
    };

    return(
        <Card className="mx-16 mt-4" sx={{ minWidth: 275 }}>
            <Accordion>
            <CardContent className="bg-light-grey">
            
            <AccordionSummary
                expandIcon={<ArrowDropDownIcon />}
                aria-controls="panel1a-content"
            >
                
            <span className="flex flex-row justify-between">
                <Typography variant="h6" className="mr-4">{appName}</Typography>
            </span>
            </AccordionSummary>
            
            </CardContent>
            <AccordionDetails>
            
            <div className="p-4">
            <form onSubmit={handleFormDefault}>
                <CardContent className="p-4">
                    { !isReadOnlyView ? 
                            <></> : <Chip className="mb-4" label={migrationStatus === Constants.MIGRATION_STATUS_NOT_ACCEPTED && isModified === true ? "In Progress" : migrationStatus} color={(migrationStatus === Constants.MIGRATION_STATUS_DECLINED) ? "error" : (migrationStatus === Constants.MIGRATION_STATUS_NOT_ACCEPTED) ? "default" : "success"} size="medium" />
                    }
                    <div className="flex flex-row justify-between">
                        <MigrationEngineerForm 
                            appId={appId}
                            appName={appName}
                            servers={serverInfo}
                            environment={appEnv}
                            isReadOnlyView={!isMigrationEngineerView}
                        />
                    </div>
                    { formValidationState === "incomplete" ?
                        <p className="text-red-600 my-4">Progress Saved! Cannot accept the migration, please fill out the required fields highlighted.</p>
                        : <></>
                    }
                    <div className="flex flex-row mb-4">
                        <div className="w-1/4">
                            <p className="text-grey-standard">Application Name</p>
                            {appName}
                        </div>
                        <div className="w-1/4">
                            <p className="text-grey-standard">Application ID</p>
                            {appId}
                        </div>
                        <div className="w-1/4">
                            <p className="text-grey-standard">Application Owner</p>
                            {appOwner}
                        </div>
                    </div>
                    <div className="flex flex-row mb-4">
                        <div className="w-1/4">
                            <p className="text-grey-standard">Assigned Migration Wave</p>
                            {migrationWave}
                        </div>
                    </div>
                    <div className="mb-8">
                        <div className="my-4">
                            <p className="text-grey-standard">Servers to Migrate</p>
                            <p>Following is a list of servers that are associated with this application. <b>Please note</b> if you deselect a server, you will be required to select a reason and specify the details for the server that you deselected. If you have additional servers to add, please list them in the Additional comments textbox.  <br></br>* Required</p>                            
                        </div>
                        <List serverInfo = {serverInfo} 
                            comments = {commentsUI} 
                            setCommentsUI = {setCommentsUI}
                            handleCheckedServer = {handleCheckedServer}
                            handleSelectedReason = {handleSelectedReason}
                            handleSpecificComment = {handleSpecificComment}
                            isReadOnlyView ={isReadOnlyView}
                            formValidationState = {formValidationState}
                        />
                    </div>
                    <div>
                        <p className="text-grey-standard text-lg font-medium">Target AWS Account Information</p>
                        <p className="ml-2 text-grey-standard"> * Required Fields </p>
                        <div className="border p-4 mt-4 mb-8">
                            <div className='flex flex-row'>
                                <div className="mb-4 w-1/2">
                                    <p className="text-grey-standard">Account Number*</p>
                                    <TextField
                                        variant="outlined"
                                        value={accountNumber}
                                        placeholder='Enter Account Number'
                                        className="w-3/4 bg-white text-sm"
                                        error={formValidationState === "incomplete" && (accountNumber === undefined || accountNumber === "")}
                                        disabled={isReadOnlyView}
                                        onChange={handleAccountNumber}
                                    />
                                </div>
                                <div className="mb-4 w-1/2">
                                    <p className="text-grey-standard">Region(s) Application is Hosted*</p>
                                    <Select 
                                        className="w-3/4" 
                                        value={regionHosted} 
                                        onChange={handleRegionHosted} 
                                        disabled={isReadOnlyView} 
                                        error={formValidationState === "incomplete" && (ConvertArrayToString([...regionHosted], ",") === "" || regionHosted === null)}
                                        multiple
                                    >                          
                                        <MenuItem value="NA">NA</MenuItem>
                                        <MenuItem value="EMEA">EMEA</MenuItem>
                                        <MenuItem value="ASPAC">ASPAC</MenuItem>
                                        <MenuItem value="ASPAC-Tokyo">ASPAC-Tokyo</MenuItem>
                                    </Select>
                                </div>
                            </div>
                        </div>
                    </div>
                    { !isReadOnlyView ? 
                        <button className="border border-grey-standard hover:bg-light-grey text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2 mb-12" type="submit" onClick={handleSaveProgress}>Save Progress</button>
                        : <></>
                    }
                    <Form
                        isReadOnlyView={isReadOnlyView}
                        form_title={"Application Assessment"}
                        questions={questions}
                        question_config={[
                            {
                                question_handler: handleAppLink,
                                question_val: appLink,
                                question_followUps_handler: [],
                                question_followUps_val: []
                            },
                            {
                                question_handler: handleAppDocLink,
                                question_val: appDocLink,
                                question_followUps_handler: [],
                                question_followUps_val: []
                            },
                            {
                                question_handler: handleAcceptAppDowntime,
                                question_val: acceptAppDowntime,
                                question_followUps_handler: [],
                                question_followUps_val: []
                            },
                            {
                                question_handler: handleTimeForTesting,
                                question_val: timeForTesting,
                                question_followUps_handler: [],
                                question_followUps_val: []
                            },
                            {
                                question_handler: handleLoadBalancer,
                                question_val: hasLoadBalancer,
                                question_followUps_handler: [handleNameHostOrIP, handleSSLTLSTermination],
                                question_followUps_val: [nameHostOrIP, SSLTLSTermination]
                            },
                            {
                                question_handler: handleDB,
                                question_val: hasDB,
                                question_followUps_handler: [handleDBManager],
                                question_followUps_val: [dbManager]
                            },
                            {
                                question_handler: handleFileShares,
                                question_val: hasFileShares,
                                question_followUps_handler: [handleStorageProtocol],
                                question_followUps_val: [storageProtocol]
                            },
                            {
                                question_handler: handleHasEmbeddedSpecific,
                                question_val: hasEmbeddedSpecifics,
                                question_followUps_handler: [handleEmbeddedSpecific],
                                question_followUps_val: [embeddedSpecifics]
                            },
                            {
                                question_handler: handleHasSpecificPorts,
                                question_val: hasNonStandardPortsProtocol,
                                question_followUps_handler: [handleSpecificPorts],
                                question_followUps_val: [nonStandardPortsProtocol]
                            },
                            {
                                question_handler: handleDisasterRecoveryEnabled,
                                question_val: disasterRecoveryEnabled,
                                question_followUps_handler:[handleApplicationRTORPO],
                                question_followUps_val: [applicationRTORPO]
                            },
                        ]} 
                        formValidationState={formValidationState}
                        isRequired={true}
                    /> 
                    { formValidationState === "incomplete" ?
                        <p className="text-red-600 mb-4">Progress Saved! Cannot accept the migration, please fill out the required fields highlighted.</p>
                        : <></>
                    }         
                    <div className="flex flex-row">
                    { !isReadOnlyView ? 
                        <button className="border border-grey-standard hover:bg-light-grey text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2" type="submit" onClick={handleSaveProgress}>Save Progress</button>
                        :   <Chip label={ migrationStatus === Constants.MIGRATION_STATUS_NOT_ACCEPTED && isModified === true ? "In Progress" : migrationStatus} color={(migrationStatus === Constants.MIGRATION_STATUS_DECLINED) ? "error" : (migrationStatus === Constants.MIGRATION_STATUS_NOT_ACCEPTED) ? "default" : "success"} size="medium" />
                    }
                    { migrationStatus === Constants.MIGRATION_STATUS_DECLINED ?
                        <p className="ml-4">{declineReason}</p>: <></>
                    }
                    <ProgressNotification isOpen={open} progressText="Progress Saved!" handleClose={() => setOpen(false)}/>
                    { !isReadOnlyView ? 
                        <DeclineMigrationStepper 
                            appId = {appId}
                            appName = {appName}
                            triggerBtnCSS = "border border-grey-standard hover:bg-light-grey text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2"
                            migrationWave = {migrationWave}
                            disableDecline = {false}
                        /> : <></>
                    }
                    { !isReadOnlyView  ?
                        <SimpleStepper
                            triggerBtnName = "Accept Migration"
                            triggerBtnCSS = "bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-6"
                            validationFtn={validateAcceptMigration}
                            dialogInfo = {[
                                {
                                    title: "Confirm Migration Wave?", 
                                    description: "You are accepting the migration for <b>" + appName + "("+ appId + ")" + "</b> application in <b>" + migrationWave + ".",
                                    dialogActions:[
                                        {name: "Accept", css:"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4"}
                                    ],
                                    hasSelectionMenu: false
                                },
                                {
                                    title: "Migration Wave Accepted",
                                    description: "Your responses have been recorded.",
                                    dialogActions: [], 
                                    hasSelectionMenu: false
                                }
                            ]}
                            hasWarning = {false}
                            appId={appId}
                        /> : <></>
                    }   
                    </div>
                </CardContent>
                </form>
            </div>
            
            </AccordionDetails>
            </Accordion>
        </Card>
    )
}