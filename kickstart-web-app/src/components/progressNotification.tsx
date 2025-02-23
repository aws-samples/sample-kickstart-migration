"use client"
import Snackbar from '@mui/material/Snackbar';
import IconButton from '@mui/material/IconButton';
import CloseIcon from '@mui/icons-material/Close';
import MuiAlert, { AlertProps } from '@mui/material/Alert';
import { forwardRef } from 'react';

interface StateInfo{
    isOpen: boolean;
    progressText: string;
    handleClose(): any;
}

export default function ProgressNotification(props: StateInfo){
    const Alert = forwardRef<HTMLDivElement, AlertProps>(function Alert(
        props,
        ref,
    ) {
        return <MuiAlert elevation={6} ref={ref} variant="filled" {...props} />;
    });

    const action = (
        <div>
            <IconButton
            size="small"
            aria-label="close"
            color="inherit"
            onClick={props.handleClose}
            >
                <CloseIcon fontSize="small" />
            </IconButton>
        </div>
    );

    return(
        <Snackbar
            open={props.isOpen}
            autoHideDuration={6000}
            onClose={props.handleClose}
            action={action}
        >
            <Alert onClose={props.handleClose} severity="success" sx={{ width: '100%' }}>
                {props.progressText}
            </Alert>
        </Snackbar>
    );
}