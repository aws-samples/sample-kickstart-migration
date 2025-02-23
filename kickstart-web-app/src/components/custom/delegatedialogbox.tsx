"use client" 
import { useState } from 'react';
import DialogBox from '@/components/dialogbox';
import Config from '@/config/config';

interface DelegateDialogConfig {
    disableDecline: boolean;
    appName: string;
    appId: string;
    isOwner: boolean;
    handleEmailChange?: any;
}

export default function DelegateDialogBox(props: DelegateDialogConfig) {
  const [emailList, setEmailList] = useState(['']);
  const [originalEmailList, setOriginalEmailList] = useState(['']);

  const userURL = Config.BASE_API_URL + "/user";

  const handleFetchEmailList = () => {
    const requestOptions = {
      method: 'GET',
      headers: { 
          'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("idToken")
      },
    };

    // make api calls to delete and add using async fetch
    fetch(userURL + "?appId=" + props.appId, requestOptions)
    .then(response =>{
        return response.json();
    })
    .then(data =>{
        // DEBUGGING PURPOSES: Print out correctly formatted data in the console
        // console.log(data.Items);

        setEmailList(data.Items.map((item:any) => item.userEmail));
        setOriginalEmailList(data.Items.map((item:any) => item.userEmail));

        // DEBUGGING PURPOSES: Print out list of emails
        // console.log(emailList);
    }).catch(error => console.log(error)); 

  }

  const handleDeleteEmail = (value:any) => {
    setEmailList(emailList.filter((email) => email !== value))
  };

  const handleAddEmail = (value:any) =>{
    setEmailList([...emailList, value])
  }

  const handleSaveEmails = (newState: string[]) =>{
    //Filter out the emails that have been added/deleted
    const added_emails = newState.filter(entry => !originalEmailList.includes(entry));
    const deleted_emails = originalEmailList.filter(entry => !newState.includes(entry));
    // DEBUGGING PURPOSES: Print out emails to add and delete
    // console.log(added_emails);
    // console.log(deleted_emails);

    const requestOptionsPOST = {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
        Authorization: "Bearer " + localStorage.getItem("idToken")
      },
      body: JSON.stringify({
        appId: props.appId,
        email: added_emails
      })
    };

    const requestOptionsDELETE = {
      method: 'DELETE',
      headers: { 
        'Content-Type': 'application/json',
        Authorization: "Bearer " + localStorage.getItem("idToken")
      },
      body: JSON.stringify({
        appId: props.appId,
        email: deleted_emails
      })
    };

    if (added_emails.length !== 0){
      // make api calls to delete and add using async fetch
      fetch(userURL, requestOptionsPOST)
      .then(response =>{
          return response.json();
      })
      .then(data =>{
          // DEBUGGING PURPOSES: Print out correctly formatted data in the console
          // console.log(data);
      }).catch(error => console.log(error)); 
    }

   
    if (deleted_emails.length !== 0){
      fetch(userURL, requestOptionsDELETE)
      .then(response =>{
          return response.json();
      })
      .then(data =>{
          // DEBUGGING PURPOSES: Print out correctly formatted data in the console
          // console.log(data);
      }).catch(error => console.log(error))
    }
  }
  
  return (
    <DialogBox 
        triggerBtnName = {props.isOwner ? "Manage Delegates" : "View Delegates"}
        triggerBtnAction = {handleFetchEmailList}
        triggerBtnDisabled = {props.disableDecline}
        title = {props.isOwner ? "Manage Delegates" : "View Delegates"}
        description = {props.isOwner ? "Please enter each email of additional delegates you would like to assign <b>" + props.appName +  "</b> (<b>" + props.appId + "</b>) to: " + "<br/><br/><b>[Acknowledgement]:</b> " + 
          "I, as the Application Owner for this application, acknowledge that I take full responsibility for the delegation of the application questionnaire to the delegated users and any actions performed by the delegated users for this application including providing answers to the questionnaire as well as accepting/declining the migration." : 
          "Shown below are the emails of additional delegates assigned to <b>" + props.appName +  "</b> (<b>" + props.appId + "</b>):"}
        dialogActions={props.isOwner ? 
          [
            {name: "Cancel", css: "border border-grey-standard hover:bg-light-grey text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4"},
            {name: "Confirm", css:"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4", action: handleSaveEmails}
          ]:
          [
            {name: "OK", css: "bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4"},
          ]
        }
        hasTextField = {props.isOwner}
        emailList = {emailList}
        handleAddEmail={handleAddEmail}
        handleDeleteEmail={handleDeleteEmail}
    /> 
  );
}