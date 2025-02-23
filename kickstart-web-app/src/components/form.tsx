import {
    TextField,
    Select,
    MenuItem,
} from '@mui/material';
import DropDownCustom from '@/components/dropdowncustom';
import Radio from '@mui/material/Radio';
import RadioGroup from '@mui/material/RadioGroup';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormControl from '@mui/material/FormControl';

/*
    FORM INFO
        Question Type 1: Textfield
        Question Type 2: Select
        Question Type 3: Select with Followup

*/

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
    isRequired?: boolean
}

interface QuestionHandlers{
    question_handler: any,
    question_val: any,
    question_followUps_handler: any[],
    question_followUps_val: string[],
    nested_question_hand? : any,
    nested_question_val? : string
    question_hide_cond?: boolean
    rows?: number
}

interface FormConfig{
    isReadOnlyView: boolean,
    form_title: string,
    question_config: QuestionHandlers[],
    questions: FormQuestions[],
    formValidationState?: string;
    isRequired?: boolean;
}

export default function Form(props:FormConfig){
    // const questions: FormQuestions[] = props.questions;

    return(
        <div>
            <p className="text-grey-standard text-lg font-medium">{props.form_title}</p>
            {props.isRequired ? <p className="ml-2 text-grey-standard"> * Required Fields</p> : <></>}
            <div className="border p-4 mt-4 mb-8"> 
                {props.questions.map((question, index) => (
                    question.question_type === "selectWithFollowUp" ? (
                        // Drop down custom followup
                        <DropDownCustom
                            ddcustom_hand={props.question_config[index].question_handler}
                            ddcustom_cond={props.question_config[index].question_val}
                            ddcustom_question_text={question.question_text}
                            ddcustom_comps={question.question_followUps ? question.question_followUps.map((followUp, followUp_index) => ({
                                question_text: followUp.question_text,
                                question_type: followUp.question_type,
                                question_val: props.question_config[index].question_followUps_val[followUp_index],
                                question_hand: props.question_config[index].question_followUps_handler[followUp_index],
                                question_options: followUp.question_type === "select"? followUp.question_options : [],
                                isNested: followUp.nested_question_text ? true : false,
                                nested_question_text: followUp.nested_question_text ? followUp.nested_question_text : "",
                                nested_question_val: followUp.nested_question_text ? props.question_config[index].nested_question_val : "",
                                nested_question_hand: followUp.nested_question_text ? props.question_config[index].nested_question_hand : ""
                            })) : []}
                            hasMoreInfo={question.infobox_title ? true : false}
                            infoBoxTitle={question.infobox_title ? question.infobox_title: ""}
                            infoBoxDescription={question.infobox_text ? question.infobox_text: ""}
                            isReadOnlyView={props.isReadOnlyView}
                            formValidationState={props.formValidationState}
                            isRequired={question.isRequired}
                        />
                    ) : (
                        question.question_type === "text" ? (
                            // text question
                            <div className="mb-4">
                                <p className="text-grey-standard">{question.question_text}</p>
                                <TextField
                                    variant="outlined"
                                    placeholder={question.placeholder_text ? question.placeholder_text : ""}
                                    className="w-3/4 bg-white text-sm"
                                    onChange={props.question_config[index].question_handler}
                                    value={props.question_config[index].question_val}
                                    error = {props.formValidationState ? props.formValidationState === "incomplete" && question.isRequired && props.question_config[index].question_val === '' : false}
                                    disabled={props.isReadOnlyView}
                                    rows={props.question_config[index].rows ? props.question_config[index].rows : 1} 
                                    multiline={props.question_config[index].rows ? true : false}
                                />
                            </div>
                        ) : (
                            question.question_type === "select" ? (
                                // select question
                                <div className="mb-4">
                                <p className="text-grey-standard">{question.question_text}</p>
                                <Select
                                    className="w-3/4"
                                    onChange={props.question_config[index].question_handler}
                                    value={props.question_config[index].question_val}
                                    error = {props.formValidationState ? props.formValidationState === "incomplete" && question.isRequired && !props.question_config[index].question_val : false}
                                    disabled={props.isReadOnlyView}
                                >
                                    {question.question_options ? question.question_options.map((option) => (
                                    <MenuItem key={option} value={option}>
                                        {option}
                                    </MenuItem>
                                    )) : []}
                                </Select>
                                </div>
                            ) : (
                                    question.question_type === "radio-group" ? (
                                        // radio group question
                                        ( props.question_config[index].question_hide_cond ? <></> : 
                                            <div className="mb-4">
                                                <p className="text-grey-standard">{question.question_text}</p>
                                                <FormControl fullWidth={true}>
                                                    <RadioGroup
                                                        value={props.question_config[index].question_val}
                                                        onChange={props.question_config[index].question_handler}
                                                    >
                                                        {question.question_options ? question.question_options.map((option) => (
                                                            <>
                                                                <div className="flex flex-row">
                                                                    <FormControlLabel value={option} control={<Radio />} label={option} disabled={props.isReadOnlyView} className="basis-1/3"/>
                                                                    {props.question_config[index].question_val === "Opt-Out" && option === "Opt-Out"? 
                                                                        <TextField
                                                                            variant="outlined"
                                                                            value={props.question_config[index].question_followUps_val[0]}
                                                                            className="basis-3/4 bg-white text-sm ml-8"
                                                                            onChange={props.question_config[index].question_followUps_handler[0]}
                                                                            placeholder="Please enter explanation"
                                                                            disabled={props.isReadOnlyView}
                                                                        />
                                                                    : <></>
                                                                    }
                                                                </div>
                                                            </>
                                                        )) : []}
                                                    </RadioGroup>
                                                </FormControl>
                                            </div> 
                                        )
                                    ) : <></>
                                )
                            )
                
                        )
                    )
                )}
            </div>
        </div>
    );
};