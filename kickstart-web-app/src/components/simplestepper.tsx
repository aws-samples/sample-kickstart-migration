"use client"
import {useState, useEffect} from 'react';
import Stepper from '@mui/material/Stepper';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogContentText from '@mui/material/DialogContentText';
import DialogTitle from '@mui/material/DialogTitle';
import WarningIcon from '@mui/icons-material/Warning';
import CloseIcon from '@mui/icons-material/Close';
import Config from '@/config/config';
import Constants from '@/constants/constants';
import parse from 'html-react-parser';
import { makeAuthenticatedRequest } from '@/helper-functions/helperFunction';

interface ButtonInfo {
    name: string;
    css: string;
}

interface DialogInfo {
    title: string;
    description: string;
    dialogActions: ButtonInfo[];
    hasSelectionMenu: boolean;
}

interface LayoutDialog {
    triggerBtnName: string;
    triggerBtnCSS: string;
    validationFtn: any;
    dialogInfo: DialogInfo[];
    hasWarning: boolean;
    appId: string;
}

export default function HorizontalStepper(props: LayoutDialog) {
  const [activeStep, setActiveStep] = useState(0);
  const [skipped, setSkipped] = useState(new Set<number>());
  const [open, setOpen] = useState(false);

  // Email paramaters
  const [appOwnerEmail, setAppOwnerEmail] = useState('');
  const [managerEmail, setManagerEmail] = useState('');
  const [appName, setAppName] = useState('');
  const [migrationWave, setMigrationWave] = useState('');

  const baseURL = Config.BASE_API_URL + "/apps/" + props.appId;

  const handleClickOpen = () => {
    if (props.validationFtn()){
      setOpen(true);
    }
  };

  const handleClose = () => {
    setOpen(false);
  };

  const isStepSkipped = (step: number) => {
    return skipped.has(step);
  };

  const handleNext = () => {
    let newSkipped = skipped;
    if (isStepSkipped(activeStep)) {
      newSkipped = new Set(newSkipped.values());
      newSkipped.delete(activeStep);
    }

    setActiveStep((prevActiveStep) => prevActiveStep + 1);
    setSkipped(newSkipped);
    console.log(activeStep);
    handleFormSubmission();
  };

  // Fetch email info
  const fetchEmailInfo = () => {
    const requestOptions = {
        method: 'GET',
        headers: { 
            'Content-Type': 'application/json',
            Authorization: "Bearer " + localStorage.getItem("idToken")
        },
    };
    // fetch(baseURL, requestOptions)
    makeAuthenticatedRequest(baseURL, { method: 'GET' })
    .then(response =>{
    return response.json();
    })
    .then(data =>{    
        // (i) Fetch email info
        setAppOwnerEmail(data.Item.appOwnerEmail);
        setManagerEmail(data.Item.managerEmail);
        setAppName(data.Item.appName);
        setMigrationWave(data.Item.migrationWave);
    })
  };

  // using fetch
  useEffect(() => {
    fetchEmailInfo();
  }, []);


  const handleFormSubmission = () => {
    const payload = {
      migrationStatus: Constants.MIGRATION_STATUS_ACCEPTED,
      isLocked: true,
      appOwnerEmail: appOwnerEmail,
      managerEmail: managerEmail,
      appName: appName,
      migrationWave: migrationWave,
      samlAppOwnerName: localStorage.getItem("signedInUser"),
      samlAppOwnerEmail: localStorage.getItem("signedInUserEmail")
    }
    const requestOptions = {
      method: 'PUT',
      headers: { 
        'Content-Type': 'application/json',
        // Authorization: "Bearer " + localStorage.getItem("idToken")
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
      <button className={props.triggerBtnCSS} onClick={handleClickOpen}>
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
            </DialogContent>
            <DialogActions>
                {activeStep !== props.dialogInfo.length-1 ? 
                <button className="border border-grey-standard hover:bg-light-grey text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4" onClick={handleClose}>
                    Cancel
                </button> : <></>}
                {props.dialogInfo.filter((dialog) => (props.dialogInfo.indexOf(dialog) == activeStep)).map((dialog) => dialog.dialogActions.map((btn, key) => (
                    <button key={key} className={btn.css} onClick={handleNext}>
                        {btn.name}
                    </button>
                )))}
            </DialogActions>
        </div>

      </Dialog>
    </div>
  );
}