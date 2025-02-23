"use client"
import { ChangeEvent } from 'react';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import TableHead from '@mui/material/TableHead';
import Checkbox from '@mui/material/Checkbox';
import TableRow from '@mui/material/TableRow';
import TextField from '@mui/material/TextField';
import Select, { SelectChangeEvent } from '@mui/material/Select';
import MenuItem from '@mui/material/MenuItem';

interface ListConfig {
    serverInfo: string[];
    comments: string;
    setCommentsUI: any;
    handleCheckedServer: any;
    handleSelectedReason: any;
    handleSpecificComment: any;
    formValidationState: string;
    isReadOnlyView: boolean;
}

export default function List(props: ListConfig) {

    const handleCommentsUI = (event: ChangeEvent<HTMLInputElement>) => {
        props.setCommentsUI(event.target.value);
    }

    const handleCheckedServer = (server: string, isChecked: boolean) => {
        props.handleCheckedServer(server, isChecked);
    };

    const handleSelectedReason = (server: string, value: any) => {
        props.handleSelectedReason(server, value);
    };

    const handleSpecificComment = (server: string, value:any) => {
        props.handleSpecificComment(server, value);
    };

    return (
        <>
            <Table
                sx={{ minWidth: 750 }}
                aria-labelledby="tableTitle"
                size={'medium'}
            >
                <TableHead className="bg-light-grey">
                    <TableRow>
                        <TableCell padding="checkbox">         
                            <Checkbox
                                color="secondary"
                                checked={false}
                            />
                        </TableCell>
                        <TableCell align="left" className="w-1/4">Server Name</TableCell>
                        <TableCell align="left" className="w-1/3"></TableCell>
                        <TableCell align="left" className="w-1/2"></TableCell>
                    </TableRow>
                </TableHead>
                <TableBody>
                    {props.serverInfo.map((server, key) =>
                        <TableRow key={key}>
                            <TableCell padding="checkbox">            
                                <Checkbox
                                    color="primary"
                                    onChange = {(e, checked) => handleCheckedServer(server, checked)}
                                    checked = {server.split(">")[1] === "true" || server.split(">")[1] === "" }
                                    disabled={props.isReadOnlyView}
                                />
                            </TableCell>
                            <TableCell align="left">{server.split(">")[0]}</TableCell>
                            { server.split(">")[1] === "false" ? 
                                <>
                                    <TableCell align="left" className="w-1/3">
                                        <p className="mr-4">Select Reason:*</p>
                                        <Select 
                                            className="w-3/4" 
                                            value={server.split(">").length === 2 ? "" : server.split(">")[2]} 
                                            onChange={(e) => handleSelectedReason(server, e.target.value)} 
                                            error={props.formValidationState === "incomplete" && server.split(">").length === 2} 
                                            disabled={props.isReadOnlyView} 
                                        >                          
                                            <MenuItem value="Decommissioned">Decommissioned</MenuItem>
                                            <MenuItem value="Other">Other</MenuItem>
                                        </Select>
                                    </TableCell>
                                    {server.split(">").length === 2 ?
                                        <TableCell align="left" className="w-1/2"></TableCell>
                                        :
                                        <TableCell align="left" className="w-1/2">
                                            <p className="mr-4">{"Please specify:*"}</p> 
                                            <TextField
                                                placeholder={"Additional comments"}
                                                variant="outlined"
                                                className="w-3/4 bg-white text-sm"
                                                value={server.split(">").length <= 3 ? "" : server.split(">")[3]} 
                                                onChange={(e) => handleSpecificComment(server, e.target.value)}
                                                error={props.formValidationState === "incomplete" && server.split(">").length <= 3}
                                                disabled={props.isReadOnlyView}
                                            />
                                        </TableCell>
                                    }
                                </>
                                :
                                <>
                                    <TableCell align="left" className="w-1/3"></TableCell>
                                    <TableCell align="left" className="w-1/2"></TableCell>
                                </>
                             }  
                        </TableRow> 
                    )}
                </TableBody>
            </Table>
            {/* { !isReadOnlyView ?  */}    {/*// for adding server to list (old version of ui)*/}
            <div>
                <TextField
                    placeholder="Additional comments"
                    variant="outlined"
                    className="w-2/3 bg-white text-sm"
                    value={props.comments}
                    onChange={handleCommentsUI}
                    disabled={props.isReadOnlyView}
                />
                {/* <TextField                                                              // for adding server to list (old version of ui)
                    placeholder="Additional Server(s) in scope (not listed)..."
                    variant="outlined"
                    className="w-2/3 bg-white text-sm"
                    value={addServersInScope}
                    onChange={(e) => setAddServersInScope(e.target.value)}
                    disabled={isReadOnlyView}
                /> */}
                {/* <button className="bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-4 px-6 rounded mr-6" onClick={() => handleAddServer(serverToAdd)} >Add Server</button> */}
            </div>
                    {/* : <></> */}
                {/* } */}
            {/* <List servers={serverInfo} addServer={handleAddServer}/> */}
        </>
    );
}