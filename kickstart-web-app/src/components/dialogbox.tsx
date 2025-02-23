"use client" 
import { useState } from 'react';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogContentText from '@mui/material/DialogContentText';
import DialogTitle from '@mui/material/DialogTitle';
import WarningIcon from '@mui/icons-material/Warning';
import CloseIcon from '@mui/icons-material/Close';
import TextField from '@mui/material/TextField';
import AddIcon from '@mui/icons-material/Add';
import Chip from '@mui/material/Chip';
import Button from '@mui/material/Button';
import Stack from '@mui/material/Stack';
import parse from 'html-react-parser';

interface ButtonInfo {
    name: string;
    css: string;
    action?: any;
}

interface LayoutDialog {
    triggerBtnName: string;
    triggerBtnAction?: any;
    triggerBtnCSS?: string;
    triggerBtnDisabled?: boolean;
    title: string;
    description: string;
    dialogActions: ButtonInfo[];
    hasWarning?: boolean;
    hasTextField?:boolean;
    emailList?: string[];
    handleAddEmail?: any;
    handleDeleteEmail?: any;
    // onChange?(): void;
}

type CallbackFunction = (result: string[]) => void;

export default function DialogBox(props: LayoutDialog) {
  const [open, setOpen] = useState(false);
  const [emailEntered, setEmailEntered] = useState('');

  const handleClickOpen = () => {
    if (props.triggerBtnAction){
      props.triggerBtnAction();
    }
    setOpen(true);
  };

  const handleClose = (event: any) => {
    setOpen(false);
  };

  const handleBtnAction =  (event: any, func?: CallbackFunction, input?: string[]) => {
    if (func && input) {
      func(input);
    }
    
    setOpen(false);
  };

  const handleDelete = (event:any, value:any) => {
    event.preventDefault();
    props.handleDeleteEmail(value);
  };

  const handleAddEmail = () =>{
    props.handleAddEmail(emailEntered);
    setEmailEntered('');
  }

  return (
    <div>
      <button className={props.triggerBtnDisabled ? "bg-grey-disabled text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2 mt-2": props.triggerBtnCSS ? props.triggerBtnCSS : "bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2 mt-2"} onClick={handleClickOpen} disabled={props.triggerBtnDisabled}>
        {props.triggerBtnName}
      </button>
      <Dialog
        open={open}
        onClose={handleClose}
        aria-labelledby="alert-dialog-title"
        aria-describedby="alert-dialog-description"
      >
        <DialogTitle id="alert-dialog-title" className="bg-light-grey border">
            <div className="flex flex-row justify-between">
                <b>{props.title}</b>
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
            {parse(props.description)}
          </DialogContentText>
          { props.hasTextField ?  
          <div>
            <TextField
              variant="outlined"
              className="w-3/4 bg-white text-sm"
              onChange={e => setEmailEntered(e.target.value)}
              value={emailEntered}
            />
            <Button className={emailEntered === '' ? "ml-4 py-4 rounded-full bg-grey-disabled" : "ml-4 py-4 rounded-full bg-amzn-gold hover:bg-light-gold"} component="label" variant="contained" disabled = {emailEntered === '' ? true : false} onClick={handleAddEmail}>
              <AddIcon className="text-navy-blue" fontSize='small'/>
            </Button>
          </div>
            : <div></div>
          }
          { props.emailList ? 
            <Stack direction="row" className="my-4" spacing={{ xs: 1, sm: 2 }} useFlexGap flexWrap="wrap">
              { props.hasTextField ? 
                props.emailList.map((email:any) => {
                  return <Chip label={email} className="bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded-full mr-2 mt-2" onDelete={(e) => handleDelete(e, email)}/>
                })
                :
                props.emailList.map((email:any) => {
                  return <Chip label={email} className="bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded-full mr-2 mt-2"/>
                })
              }
            </Stack>
            : <></>
          }
        </DialogContent>
        <DialogActions>
            {props.dialogActions.map((btn, key) => (
                <button key={key} className={btn.css} onClick={btn.action ? (e) => handleBtnAction(e, btn.action, props.emailList) : handleClose}>
                    {btn.name}
                </button>
            ))}
        </DialogActions>
      </Dialog>
    </div>
  );
}