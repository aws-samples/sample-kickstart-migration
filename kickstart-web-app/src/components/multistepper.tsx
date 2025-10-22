"use client"
import {useState} from 'react';
import Stepper from '@mui/material/Stepper';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogContentText from '@mui/material/DialogContentText';
import DialogTitle from '@mui/material/DialogTitle';
import WarningIcon from '@mui/icons-material/Warning';
import CloseIcon from '@mui/icons-material/Close';
import Select,{ SelectChangeEvent }  from '@mui/material/Select';
import MenuItem from '@mui/material/MenuItem';
import TextField from '@mui/material/TextField';
import Config from '@/config/config';
import Constants from '@/constants/constants';
import parse from 'html-react-parser';
import { makeAuthenticatedRequest } from '@/helper-functions/helperFunction';

interface ButtonInfo {
    name: string;
    css: string;
    nextStepIndex: number;
}

interface TextFieldSpec{
  containsTF: boolean;
  rows: number;
  placeholder: string;
}

interface DialogInfo {
    title: string;
    description: string;
    dialogActions: ButtonInfo[];
    hasSelectionMenu : boolean;
    hasTextField : TextFieldSpec;
}

interface LayoutDialog {
    triggerBtnName: string;
    triggerBtnCSS: string;
    triggerBtnDisabled: boolean;
    triggerBtnClick: any;
    dialogInfo: DialogInfo[];
    hasWarning: boolean;
    appId: string;
}

export default function MultiStepper(props: LayoutDialog) {
  const [activeStep, setActiveStep] = useState(0);
  const [skipped, setSkipped] = useState(new Set<number>());
  const [open, setOpen] = useState(false);
  const [selection, setSelection] = useState('');
  const [decomNum, setDecomNum] = useState('');
  const [otherReason, setOtherReason] = useState('');
  const [comments, setComments] = useState('');
  const [declineReason, setDeclineReason] = useState('');
  const [initialSelect, setInitialSelect] = useState(true);
  const [nextAvailableWave, setNextAvailableWave] = useState("");
  const [reassignmentConfirmed, setReassignmentConfirmed] = useState(false); 

  // Email paramaters
  const [appOwner, setAppOwner] = useState('');
  const [appOwnerEmail, setAppOwnerEmail] = useState('');
  const [managerEmail, setManagerEmail] = useState('');
  const [appName, setAppName] = useState('');
  const [migrationWave, setMigrationWave] = useState('');

  const baseURL = Config.BASE_API_URL + "/apps/" + props.appId;

  // Fetch accept data from the database
  const fetchCommentsAndEmailInfo = () => {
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
        // (i) Fetch email info
        setAppOwner(data.Item.appOwner)
        setAppOwnerEmail(data.Item.appOwnerEmail);
        setManagerEmail(data.Item.managerEmail);
        setAppName(data.Item.appName);
        setMigrationWave(data.Item.migrationWave);  

        // (ii) Fetch comments
        if (data.Item.comments != null)
          setComments(data.Item.comments);
      })
  };

  // Fetch next available wave from the database
  // const fetchNextAvailableWave = () => {
  //   const fetchURL = baseURL + "/nextWave";
  //   const requestOptions = {
  //       method: 'GET',
  //       headers: { 
  //           'Content-Type': 'application/json',
  //           Authorization: "Bearer " + localStorage.getItem("idToken")
  //       },
  //   };
  //   fetch(fetchURL, requestOptions)
  //   .then(response => {
  //       return response.json();
  //   })
  //   .then(data => {
  //       console.log(data);    
  //       // Fetch next available wave
  //       setNextAvailableWave(data.alternate_wave);
  //       props.triggerBtnClick(data.alternate_wave);
  //   })
  // };

  const handleNextStep = (nextStep:number) => {
    if (initialSelect){
      setDeclineReason(selection);
      if (selection == "Conflict"){
        // if (nextAvailableWave == ""){
        //   setActiveStep((prevActiveStep) => prevActiveStep + 4);
        // }else{
        //   setActiveStep((prevActiveStep) => prevActiveStep + 1);
        // }
        setActiveStep((prevActiveStep) => prevActiveStep + 1);
        setInitialSelect(false);
      }else if (selection == "Decommissioned"){
        setActiveStep((prevActiveStep) => prevActiveStep + 1);
        setInitialSelect(false);
      }else if (selection == "OtherCloudProvider"){
        setActiveStep((prevActiveStep) => prevActiveStep + 1);
        setInitialSelect(false);
      }else{
        setActiveStep((prevActiveStep) => prevActiveStep + 1);
        setInitialSelect(false);
      }
    }else{
      setActiveStep(nextStep);
      if (nextStep == 2){
        handleAcceptFormSubmission();
      }else if (nextStep == 3){
        handleDeclineFormSubmission();
      }else if (nextStep == 5){
        if (reassignmentConfirmed){
          handleClose();
          handleReassignment();
        }else{
          setReassignmentConfirmed(true);
        }
      }
    }
  }

  const handleChange = (event: any) => {
      setOtherReason(event.target.value);
  };

  const handleClickOpen = () => {
    // fetchNextAvailableWave();
    fetchCommentsAndEmailInfo();
    setOpen(true);
  };

  const handleClose = () => {
    setOpen(false);
  };

  const isStepSkipped = (step: number) => {
    return skipped.has(step);
  };

  const handleCancel = () => {
    setActiveStep(0);
    setInitialSelect(true);
    setOpen(false);
    setSelection('');
    setOtherReason('');
    setDecomNum('');
  };

  const handleSelectionChange = (event: SelectChangeEvent) => {
    setSelection(event.target.value as string);
  };

  const handleDeclineFormSubmission = () => {
    let payload = {
      migrationStatus: Constants.MIGRATION_STATUS_DECLINED,
      appOwner: appOwner,
      declineReason: declineReason,
      comments: comments,
      isLocked: true,
      appOwnerEmail: appOwnerEmail,
      managerEmail: managerEmail,
      appName: appName,
      migrationWave: migrationWave,
      samlAppOwnerName: localStorage.getItem("signedInUser"),
      samlAppOwnerEmail: localStorage.getItem("signedInUserEmail")
    };

    let nl = "";
    let commentText = "";
    if (payload.comments !== "")
      nl = "\n";
    else
     payload.comments = "";
    
    if (selection == "Conflict"){
      commentText = "Date conflicts with other planned activities: " + otherReason;
    }

    if (selection == "Decommissioned"){
      commentText = "Application to be decommissioned: " + otherReason;
    }

    if(selection == "OtherCloudProvider"){
      commentText = "Application will be migrated to other cloud provider: " + otherReason;
    }

    if(selection == "Other"){
      commentText = "App Owner declined migration reason: " + otherReason;
    }

    payload.comments = payload.comments.concat(nl + commentText);
    payload.declineReason = commentText;

    const requestOptions = {
      method: 'PUT',
      headers: { 
        'Content-Type': 'application/json',
        Authorization: "Bearer " + localStorage.getItem("idToken")
      },
      body: JSON.stringify(payload)
    };
    fetch(baseURL, requestOptions)
    makeAuthenticatedRequest(baseURL, { method: 'PUT', body: JSON.stringify(payload) })
      .then(response =>{
        return response.json();
      })
      .then(data =>{
        // DEBUGGING PURPOSES: Print out correctly formatted data in the console
        console.log(data);
      })
      setTimeout(function(){
        window.location.reload();
      }, 1000);
  };

  const handleAcceptFormSubmission = () => {
    let payload = {
      migrationStatus: Constants.MIGRATION_STATUS_ACCEPTED,
      migrationWave: nextAvailableWave,
      waveDate: nextAvailableWave.split("-")[1],
      waveNumber: nextAvailableWave.split("–")[0].split(" ")[1],
      comments: comments,
      isLocked: true,
      appOwner: appOwner,
      appOwnerEmail: appOwnerEmail,
      managerEmail: managerEmail,
      appName: appName,
      samlAppOwnerName: localStorage.getItem("signedInUser"),
      samlAppOwnerEmail: localStorage.getItem("signedInUserEmail")
    };

    if(selection == "Conflict"){
      let nl = ""
      if (payload.comments !== "")
        nl = "\n";
      payload.comments = payload.comments.concat(nl + "Re-scheduled by app owner for next wave " + nextAvailableWave);
    }

    const requestOptions = {
      method: 'PUT',
      headers: { 
        'Content-Type': 'application/json',
        Authorization: "Bearer " + localStorage.getItem("idToken")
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
      setTimeout(function(){
        window.location.reload();
      }, 1000);
  };

  const handleReassignment = () => {
    let payload = {
      migrationWave: nextAvailableWave,
      waveDate: nextAvailableWave.split("-")[1],
      waveNumber: nextAvailableWave.split("–")[0].split(" ")[1],
    };

    const requestOptions = {
      method: 'PUT',
      headers: { 
        'Content-Type': 'application/json',
        Authorization: "Bearer " + localStorage.getItem("idToken")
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
      setTimeout(function(){
        window.location.reload();
      }, 1000);
  };

  return (
    <div>
      <button className={props.triggerBtnDisabled ? "bg-grey-disabled text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2 mt-2": props.triggerBtnCSS} onClick={handleClickOpen} disabled={props.triggerBtnDisabled}>
        {props.triggerBtnName}
      </button>
      <Dialog
        open={open}
        onClose={handleClose}
        aria-labelledby="alert-dialog-title"
        aria-describedby="alert-dialog-description"
      >
        <Stepper activeStep={activeStep}>
            {props.dialogInfo.map((label, index) => {
            const stepProps: { completed?: boolean } = {};
            if (isStepSkipped(index)) {
                stepProps.completed = false;
            }
            return (
                <></>
            );
            })}
        </Stepper>            
        <div>
            <DialogTitle id="alert-dialog-title" className="bg-light-grey border">
                <div className="flex flex-row justify-between">
                    <b>{props.dialogInfo.filter((dialog) => (props.dialogInfo.indexOf(dialog) == activeStep)).map((dialog) => dialog.title)}</b>
                    <div>
                        {props.hasWarning ? <WarningIcon className="text-light-gold mb-1 mr-8"/> : null}
                        <button onClick={handleClose} >
                            <CloseIcon className="text-right" fontSize='small'/>
                        </button>
                    </div>
                </div>
            </DialogTitle>
            <DialogContent>
                <DialogContentText id="alert-dialog-description" className="py-4">
                    {props.dialogInfo.filter((dialog) => (props.dialogInfo.indexOf(dialog) == activeStep)).map((dialog) => parse(dialog.description))}
                </DialogContentText>
                {props.dialogInfo.filter((dialog) => (props.dialogInfo.indexOf(dialog) == activeStep)).map((dialog, key) => dialog.hasSelectionMenu ? 
                <Select className="w-3/4" key={key} onChange={handleSelectionChange} value={selection}>                          
                    <MenuItem value="Conflict">Date conflicts with other planned activities</MenuItem>
                    <MenuItem value="Decommissioned">Application to be decommissioned</MenuItem>
                    <MenuItem value="OtherCloudProvider">Application will be migrated to other cloud provider</MenuItem>
                    <MenuItem value="Other">Other</MenuItem>
                </Select>: <></>)}
                {props.dialogInfo.filter((dialog) => (props.dialogInfo.indexOf(dialog) == activeStep)).map((dialog, key) => dialog.hasTextField.containsTF ? 
                      <TextField placeholder={dialog.hasTextField.placeholder} key={key} rows={dialog.hasTextField.rows} multiline variant="outlined" className="w-3/4" onChange={handleChange}/> : <></> 
                )}
            </DialogContent>
            <DialogActions>
                {((activeStep !== 6) && (activeStep !== 5))  ? 
                <button className="border border-grey-standard hover:bg-light-grey text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4" onClick={handleCancel}>
                    Cancel
                </button> : <></>}
                {props.dialogInfo.filter((dialog) => (props.dialogInfo.indexOf(dialog) == activeStep)).map((dialog) => dialog.dialogActions.map((btn, key) => (
                    // <button key={key} className={btn.css} onClick={selection === "OtherCloudProvider" ? handleSkipToDecline : handleNext}>
                    // <button key={key} className={btn.css} onClick={() => setActiveStep(btn.nextStepIndex)}>
                    <button key={key} 
                            disabled={selection === "" || 
                                      selection === "Other" && otherReason === "" && activeStep === 1 ||
                                      selection === "Conflict" && otherReason === "" && activeStep === 1
                                      ? true : false} 
                            className={selection === "" || 
                                      selection === "Other" && otherReason === "" && activeStep === 1 ||
                                      selection === "Conflict" && otherReason === "" && activeStep === 1 
                                      ? "bg-grey-disabled text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4" : btn.css} 
                            onClick={() => handleNextStep(btn.nextStepIndex)}>
                        {btn.name}
                    </button>
                )))}
            </DialogActions>
        </div>
      </Dialog>
    </div>
  );
}