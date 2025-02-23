"use client"
import { useState } from 'react';
import { styled, useTheme } from '@mui/material/styles';
import Drawer from '@mui/material/Drawer';
import Typography from '@mui/material/Typography';
import MuiAppBar, { AppBarProps as MuiAppBarProps } from '@mui/material/AppBar';
import Questions from "@/config/questions_buildPlanInfo.json";
import IconButton from '@mui/material/IconButton';
import ChevronLeftIcon from '@mui/icons-material/ChevronLeft';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import TextField from '@mui/material/TextField';
import Form from '@/components/form';
import Config from '@/config/config';
import ProgressNotification from '@/components/progressNotification';

const drawerWidth = 840;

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

interface MigrationEngineerFormConfig{
    appId: string;
    appName: string;
    servers: string[];
    environment: string;
    isReadOnlyView: boolean;
}

const initialState = {
    architectureDiagramLink: '',
    plannedCutoverDate: '',
    additionalInfo: ''
}

const Main = styled('main', { shouldForwardProp: (prop) => prop !== 'open' })<{
  open?: boolean;
}>(({ theme, open }) => ({
  flexGrow: 1,
  padding: theme.spacing(3),
  transition: theme.transitions.create('margin', {
    easing: theme.transitions.easing.sharp,
    duration: theme.transitions.duration.leavingScreen,
  }),
  marginRight: -drawerWidth,
  ...(open && {
    transition: theme.transitions.create('margin', {
      easing: theme.transitions.easing.easeOut,
      duration: theme.transitions.duration.enteringScreen,
    }),
    marginRight: 0,
  }),
  /**
   * This is necessary to enable the selection of content. In the DOM, the stacking order is determined
   * by the order of appearance. Following this rule, elements appearing later in the markup will overlay
   * those that appear earlier. Since the Drawer comes after the Main content, this adjustment ensures
   * proper interaction with the underlying content.
   */
  position: 'relative',
}));

interface AppBarProps extends MuiAppBarProps {
  open?: boolean;
}

const AppBar = styled(MuiAppBar, {
  shouldForwardProp: (prop) => prop !== 'open',
})<AppBarProps>(({ theme, open }) => ({
  transition: theme.transitions.create(['margin', 'width'], {
    easing: theme.transitions.easing.sharp,
    duration: theme.transitions.duration.leavingScreen,
  }),
  ...(open && {
    width: `calc(100% - ${drawerWidth}px)`,
    transition: theme.transitions.create(['margin', 'width'], {
      easing: theme.transitions.easing.easeOut,
      duration: theme.transitions.duration.enteringScreen,
    }),
    marginRight: drawerWidth,
  }),
}));

const DrawerHeader = styled('div')(({ theme }) => ({
  display: 'flex',
  alignItems: 'center',
  padding: theme.spacing(0, 1),
  // necessary for content to be below app bar
  ...theme.mixins.toolbar,
  justifyContent: 'flex-start',
}));

export default function MigrationEngineerForm(props: MigrationEngineerFormConfig) {
    const theme = useTheme();

    // Question text
    const questions: FormQuestions[] = Questions;
    const [architectureDiagramLink, setArchitectureDiagramLink] = useState('');
    const [plannedCutoverDate, setPlannedCutoverDate] = useState('');
    const [additionalInfo, setAdditionalInfo] = useState('');

    // Form states
    const [open, setOpen] = useState(false);
    const [saveOpen, setSaveOpen] = useState(false);
    const baseURL = Config.BASE_API_URL + "/apps/" + props.appId;

    // Fetch accept data from the database
    const fetchAcceptData = () => {
        const requestOptions = {
            method: 'GET',
            headers: { 
                'Content-Type': 'application/json',
                Authorization: "Bearer " + localStorage.getItem("idToken")
            },
        };
        fetch(baseURL, requestOptions)
        .then(response =>{
        return response.json();
        })
        .then(data =>{
            // DEBUGGING PURPOSES: Print out data from api call
            // console.log(data.Item);
            
            // (i) Format the data to be JSON data type
            const acceptInfo = data.Item;

            // (ii) Set default values of form
            setArchitectureDiagramLink(acceptInfo.architectureDiagramLink);
            setPlannedCutoverDate(acceptInfo.plannedCutoverDate);
            setAdditionalInfo(acceptInfo.additionalInfo);            
        })
    };


    const handleArchitectureDiagramLink = (event: any) => {
        setArchitectureDiagramLink(event.target.value);
    };

    const handlePlannedCutoverDate = (event: any) => {
        setPlannedCutoverDate(event.target.value);
    };

    const handleAdditionalInfo = (event: any) => {
        setAdditionalInfo(event.target.value);
    };

    const handleDrawerOpen = () => {
        setOpen(true);
        fetchAcceptData();
    };

    const handleDrawerClose = () => {
        setOpen(false);
    };


    const handleUpdateForm = (event: any) => {
        event.preventDefault();
        setSaveOpen(true);
        const payload = {
            ...initialState,
            architectureDiagramLink: architectureDiagramLink,
            plannedCutoverDate: plannedCutoverDate,
            additionalInfo: additionalInfo,
            migrationEngineerformEditorEmail: localStorage.getItem("signedInUserEmail")
        }

        let requestOptions = {
            method: 'PUT',
            headers: { 
                'Content-Type': 'application/json',
                Authorization: "Bearer " + localStorage.getItem("idToken")
            },
            body: JSON.stringify(payload)
        };

        fetch(baseURL, requestOptions)
        .then(response =>{
            return response.json();
        })
        .then(data =>{
            // DEBUGGING PURPOSES: Print out data in the console
            // console.log(data);
        })

      };

    return (
        <div>
            <button className={"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2 mb-4"} onClick={handleDrawerOpen}>
                {props.isReadOnlyView ? "View Build Plan Info" : "Manage Build Plan Info"}
            </button>
            <Drawer
                sx={{
                width: drawerWidth,
                flexShrink: 0,
                '& .MuiDrawer-paper': {
                    width: drawerWidth,
                },
                }}
                variant="persistent"
                anchor="right"
                open={open}
                className="px-4"
            >
                <DrawerHeader>
                    <IconButton onClick={handleDrawerClose}>
                        <p className={"text-sm"}>Back</p>
                        {theme.direction === 'rtl' ? <ChevronLeftIcon /> : <ChevronRightIcon />}
                    </IconButton>
                </DrawerHeader>
                <Typography variant="h5" className="pt-6 text-center">{props.appName}</Typography>
                <Typography variant="subtitle1" className="pb-6 text-center">({props.appId})</Typography>
                <br/>
                <div className="mx-4 mt-4">
                    <Form
                        isReadOnlyView={props.isReadOnlyView}
                        form_title={"Application Specific Info"}
                        questions={questions}
                        question_config={[
                            {
                                question_handler: handleArchitectureDiagramLink,
                                question_val: architectureDiagramLink,
                                question_followUps_handler: [],
                                question_followUps_val: []
                            },
                            {
                                question_handler: handlePlannedCutoverDate,
                                question_val: plannedCutoverDate,
                                question_followUps_handler: [],
                                question_followUps_val: []
                            }
                        ]} 
                    />
                </div>
                <div className="mx-4 mb-4">
                    <p className="text-grey-standard text-lg font-medium">Additional Notes</p>
                    <TextField
                        variant="outlined"
                        placeholder="Additional Notes..."
                        className="w-3/4 bg-white text-sm mt-2"
                        onChange={handleAdditionalInfo}
                        value={additionalInfo}
                        disabled={props.isReadOnlyView}
                        rows={4}
                        multiline={true}
                    />
                    { !props.isReadOnlyView ? 
                        <button className="bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2 mb-4 w-1/3 mt-4" type="submit" onClick={handleUpdateForm}>Save Progress</button>
                        :   <></>
                    }
                    <ProgressNotification isOpen={saveOpen} progressText="Progress Saved!" handleClose={() => setSaveOpen(false)}/>
                </div>
                <></>
            </Drawer>
        </div>
    );
}