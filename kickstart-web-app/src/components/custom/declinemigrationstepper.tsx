"use client"
import { useState } from "react";
import MultiStepper from "@/components/multistepper";

interface declineMigrationDetails{
    appId: string,
    appName: string,
    triggerBtnCSS: string,
    migrationWave: string,
    disableDecline: boolean
}

export default function DeclineMigrationStepper(props: declineMigrationDetails){
    // Data states
    const [nextAvailableWave, setNextAvailableWave] = useState('');

    // Adjust text box values
    const handleClick = (value: string) => {
        setNextAvailableWave(value.split("-")[0] + " - " + value.split("-")[1].trim().split(" ")[0] +  " " + value.split(", ")[1]);
    };

    return(
        <MultiStepper
            triggerBtnName = "Decline Migration"
            triggerBtnCSS = {props.triggerBtnCSS}
            triggerBtnDisabled = {props.disableDecline}
            triggerBtnClick = {handleClick}

            // Stepper indexing starts at 0
            dialogInfo = {[
                // Dialog box 0
                {
                    title: "Decline Migration?",
                    description: "You are declining for <b>" + props.appName + "("+ props.appId + ")" + "</b> application in <b>" + props.migrationWave + "</b>. <br/> <br/>Select a reason you are declining this migration wave:",
                    dialogActions: [
                        {name: "Decline", css:"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4", nextStepIndex:1}
                    ], 
                    hasSelectionMenu: true,
                    hasTextField: {
                        containsTF: false,
                        rows: 1,
                        placeholder: ""
                    }
                },

                // Dialog box 1
                {
                    title: "Decline Migration Wave?",
                    description: "You are declining for <b>" + props.appName + "("+ props.appId + ")" + "</b> application in <b>" + props.migrationWave + "</b>. <br/> <br/>Explain reason.",
                    dialogActions: [
                        {name: "Decline", css:"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4",  nextStepIndex: 3}
                    ], 
                    hasSelectionMenu: false,
                    hasTextField: {
                        containsTF: true,
                        rows: 4,
                        placeholder: ""
                    }
                },

                // Dialog box 2
                {
                    title: "Migration Wave Accepted",
                    description: "Your responses have been recorded.",
                    dialogActions: [], 
                    hasSelectionMenu: false,
                    hasTextField: {
                        containsTF: false,
                        rows: 1,
                        placeholder: ""
                    }
                },

                // Dialog box 3
                {
                    title: "Migration Wave Declined",
                    description: "Your responses have been recorded.",
                    dialogActions: [], 
                    hasSelectionMenu: false,
                    hasTextField: {
                        containsTF: false,
                        rows: 1,
                        placeholder: ""
                    }
                },

                // Dialog box 4
                {
                    title: "Reassign to Alternative Migration Wave?",
                    description: "Do you want to reassign <b>" + props.appName + "</b> to <b>" + nextAvailableWave + "</b> (next available wave) as a migration wave instead?",
                    dialogActions: [
                        {name: "No", css:"border border-grey-standard hover:bg-light-grey text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4", nextStepIndex: 1},
                        {name: "Yes", css:"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4", nextStepIndex: 5}
                    ], 
                    hasSelectionMenu: false,
                    hasTextField: {
                        containsTF: false,
                        rows: 1,
                        placeholder: ""
                    }
                },

                // Dialog box 5
                {
                    title: "Reassign Confirmation",
                    description: "Please click OK to reassign <b>" + props.appName + " ("+ props.appId + ")" + "</b> to <b>"  + nextAvailableWave + "</b> (next available wave). Please proceed with filling out the KickStart questionnaire and accept migration of the application for the reassigned wave.",
                    dialogActions: [
                        {name: "OK", css:"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4", nextStepIndex: 5}
                    ], 
                    hasSelectionMenu: false,
                    hasTextField: {
                        containsTF: false,
                        rows: 1,
                        placeholder: ""
                    }
                },
            ]}
            hasWarning = {false}
            appId={props.appId}
        />
    );
}