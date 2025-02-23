"use client"
import Select from '@mui/material/Select';
import TextField from '@mui/material/TextField';
import MenuItem from '@mui/material/MenuItem';
import DialogBox from "@/components/dialogbox";
import WarningIcon from '@mui/icons-material/Warning';

/*
    props:
        ddcustom_hand           // function
        ddcustom_val            // value, string
        ddcustom_cond           // value, string
        ddcustom_question_text  // value, string
        ddcustom_comps          // array / object, textfield or selection...
            specify component (text, select)
            handler function
            value / default value if needed
        hasMoreInfo             // boolean
        infoBoxTitle            // string
        infoBoxDescription      // string;
        isReadOnlyView        // value, boolean
*/

interface FollowUpQuestions {
    question_text: string;
    question_type: string;
    question_val: string;
    question_hand: any;
    question_options?: string[];
    isNested?: boolean;
    nested_question_text?: string;
    nested_question_val?: string;
    nested_question_hand?: any;
}

interface DropDownCustomConfig {
    ddcustom_hand: any;
    ddcustom_cond: string;
    ddcustom_question_text: string;
    ddcustom_comps: FollowUpQuestions[];
    hasMoreInfo?: boolean;
    infoBoxTitle?: string;
    infoBoxDescription?: string;
    isReadOnlyView: boolean;
    formValidationState?: string;
    isRequired?:boolean;
}


export default function DropDownCustom(props: DropDownCustomConfig){
    return(
        <div>
            <div className="mb-4">
                <div className="flex flex-row">
                    <p className="text-grey-standard">{props.ddcustom_question_text}</p>
                    {props.hasMoreInfo ? 
                        <div className="flex flex-row w-1/2">
                            <DialogBox 
                                triggerBtnName = "Info"
                                triggerBtnCSS = "underline text-blue-800 pl-4 pr-2"
                                title = {props.infoBoxTitle ? props.infoBoxTitle : ""}
                                description = {props.infoBoxDescription ? props.infoBoxDescription : ""}
                                dialogActions={[
                                    {name: "OK", css:"bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-16 rounded mr-4 mb-4"}
                                ]}
                                hasWarning = {true}
                            />
                            <WarningIcon className="text-light-gold mb-1"/> 
                        </div> 
                        : <></>
                    }
                </div>
                <Select 
                    className="w-3/4" 
                    onChange={props.ddcustom_hand} 
                    value={props.ddcustom_cond} 
                    error={props.formValidationState ? props.formValidationState === "incomplete" && props.isRequired && props.ddcustom_cond === '': false}
                    disabled={props.isReadOnlyView}
                >                          
                    <MenuItem value="Yes">Yes</MenuItem>
                    <MenuItem value="No">No</MenuItem>
                    <MenuItem value="I don't know">I don&apos;t know</MenuItem>
                </Select>
            </div>
            {props.ddcustom_cond === "Yes" ? 
                <div className="mb-4">
                    {props.ddcustom_comps.map((question) => {
                        return (
                            <div className="mb-4">
                                <p className="text-grey-standard">{question.question_text}</p>
                                {/* Text field followup question */}
                                { question.question_type === "text" ? 
                                    <TextField
                                        variant="outlined"
                                        className="w-3/4 bg-white text-sm"
                                        onChange={question.question_hand}
                                        value={question.question_val}
                                        error={props.formValidationState ? props.formValidationState === "incomplete" && props.isRequired && question.question_val === '': false}
                                        disabled={props.isReadOnlyView}
                                    />
                                    : <></>
                                }

                                {/* Select field followup question */}
                                { question.question_type === "select" ? 
                                    <>
                                        <div className="w-1/2">
                                            <Select 
                                                className="w-3/4" 
                                                onChange={question.question_hand} 
                                                value={question.question_val}
                                                error={props.formValidationState ? props.formValidationState === "incomplete" && props.isRequired && question.question_val === '': false}
                                                disabled={props.isReadOnlyView}
                                            >
                                                { question.question_options ? question.question_options.map((option) => {
                                                        return(<MenuItem value={option}>{option}</MenuItem>)
                                                    }) : <></>
                                                }                          
                                            </Select>

                                        </div>
                                        {/* Nested text field followup question to select followup question */}
                                        { question.isNested && question.question_val !== "I don't know" && question.question_val !== ""? 
                                            <div className= "my-4">
                                                <p className="text-grey-standard">{question.nested_question_text}</p>
                                                <TextField
                                                    variant="outlined"
                                                    className="w-3/4 bg-white text-sm"
                                                    onChange={question.nested_question_hand}
                                                    value={question.nested_question_val}
                                                    error={props.formValidationState ? props.formValidationState === "incomplete" && props.isRequired && question.nested_question_val === '': false}
                                                    disabled={props.isReadOnlyView}
                                                />
                                            </div>
                                            : <></> 
                                        }
                                    </>
                                    : <></>
                                }
                            </div>
                        )
                    })
                    }
                </div>
                : <></>
            }
        </div>
    );
}