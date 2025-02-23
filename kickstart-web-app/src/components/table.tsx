"use client"
import {useState} from 'react';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import Checkbox from '@mui/material/Checkbox';
import TablePagination from '@mui/material/TablePagination';
import TableHead from '@mui/material/TableHead';
import TableRow from '@mui/material/TableRow';
import CardContent from '@mui/material/CardContent';
import Typography from '@mui/material/Typography';
import RefreshButton from '@/components/refreshbutton';
import DeclineMigrationStepper from '@/components/custom/declinemigrationstepper';
import DelegatedDialogBox from '@/components/custom/delegatedialogbox';
import Searchbar from '@/components/searchbar';
 
interface rowInfo{
    appName: string,
    appId: string
    appOwner: string
    migrationWave: string
    Servers: string,
    migrationStatus: string,
    isChecked: boolean,
    isOwner: boolean,
}

interface tableDetails{
    title: string,
    buttonText: string,
    handleBtnClick: any,
    rows: rowInfo[],
    handleChecked: any,
    hasMultiStepper?: boolean,
    hasDelegation?: boolean
}
  
  export default function DataTable(props:tableDetails) {
    // Table states
    const [page, setPage] = useState(0);
    const [rowsPerPage, setRowsPerPage] = useState(5);
    const [rowCount, setCount] = useState(0);
    const [disableDecline, setDisableDecline] = useState(true);
    const [disableAccept, setDisableAccept] = useState(true);

    // Decline Migration state
    const [newMigrationWave, setNewMigrationWave] = useState('');
    const [appId, setAppId] = useState('');
    const [appName, setAppName] = useState('');
    const [migrationWave, setMigrationWave] = useState('');
    const [isOwner, setIsOwner] = useState(false);

    const handleChecked = (row: rowInfo) => {
        props.handleChecked(row);
        let count = rowCount;
        if (row.isChecked === false){
            count = rowCount + 1;
        }else{
            count = rowCount - 1;
        }
        setCount(count);
        
        if (count > 0){
            setDisableAccept(false);
        }else{
            setDisableAccept(true);
        }

        if (count === 1){
            setAppId(row.appId);
            setAppName(row.appName);
            setMigrationWave(row.migrationWave);
            setDisableDecline(false);
            setIsOwner(row.isOwner);
        }else{
            setDisableDecline(true);
        }
    
    };

    const handleChangePage = (event: unknown, newPage: number) => {
        setPage(newPage);
    };

    const handleChangeRowsPerPage = (event: React.ChangeEvent<HTMLInputElement>) => {
        setRowsPerPage(parseInt(event.target.value, 10));
        setPage(0);
    };

    // Avoid a layout jump when reaching the last page with empty rows.
    const emptyRows =
    page > 0 ? Math.max(0, (1 + page) * rowsPerPage - props.rows.length) : 0;

    return (
        <>
        <CardContent className="bg-light-grey">
          <div className="px-4">
              <span className="flex flex-row justify-between mb-2">
                  <Typography variant="h6" className="pt-4">{props.title}</Typography>
                    <div className = "flex flex-row">
                        { props.hasDelegation ? 
                           <DelegatedDialogBox 
                                disableDecline = {disableDecline}
                                appName = {appName}
                                appId = {appId}
                                isOwner = {isOwner}
                            /> 
                        : <></>
                        }   
                        <div className="mt-2">
                            <button className={disableAccept ? "bg-grey-disabled text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2" : "bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2"} onClick={props.handleBtnClick} disabled={disableAccept}>{props.buttonText}</button>
                        </div>
                        { props.hasMultiStepper ?
                            <DeclineMigrationStepper 
                                appId = {appId}
                                appName = {appName}
                                triggerBtnCSS = "bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded mr-2 mt-2"
                                migrationWave = {migrationWave}
                                disableDecline = {disableDecline}
                            />
                        : <></>}
                        <div>
                            <RefreshButton/>
                        </div>
                    </div>
              </span>
              {/* <Searchbar                                                // Search bar ui component (old ui code)
                placeholderText="Find Application by App Name or App ID" 
                value=''
                css="w-2/3 bg-white"
              /> */}
          </div>
        </CardContent>
        <Table sx={{ minWidth: 650 }} aria-label="simple table">
            <TableHead className="bg-light-grey">
                <TableRow>
                    <TableCell padding="checkbox">
                        <Checkbox
                            color="primary"
                            checked={false}
                            disabled
                        />
                    </TableCell>
                    <TableCell align="left">App Name</TableCell>
                    <TableCell align="left">App ID</TableCell>
                    <TableCell align="left">App Owner</TableCell>
                    <TableCell align="left">Migration Wave</TableCell>
                    <TableCell align="left">Server Count</TableCell>
                    <TableCell align="left">Status</TableCell>
                </TableRow>
            </TableHead>
            <TableBody>
                {(rowsPerPage > 0
                    ? props.rows.slice(page * rowsPerPage, page * rowsPerPage + rowsPerPage)
                    : props.rows
                ).map((row) => (
                    <TableRow
                        key={row.appId}
                        sx={{ '&:last-child td, &:last-child th': { border: 0 } }}
                    >
                        <TableCell padding="checkbox">
                            <Checkbox
                                color="primary"
                                checked={row.isChecked}
                                // onChange={() => props.handleChecked(row)}
                                onChange={() => handleChecked(row)}
                            />
                        </TableCell>
                        <TableCell component="th" scope="row">
                        {row.appName}
                        </TableCell>
                        <TableCell align="left">{row.appId}</TableCell>
                        <TableCell align="left">{row.appOwner}</TableCell>
                        <TableCell align="left">{row.migrationWave.split(" Wave")[0]}</TableCell>
                        <TableCell align="left">{row.Servers.split(",").length}</TableCell>
                        <TableCell align="left">{row.migrationStatus}</TableCell>
                    </TableRow>
                ))}
                {emptyRows > 0 && (
                    <TableRow style={{ height: 53 * emptyRows }}>
                    <TableCell colSpan={6} />
                    </TableRow>
                )}
            </TableBody>
            </Table>
            <TablePagination
                rowsPerPageOptions={[5, 10]}
                component="div"
                count={props.rows.length}
                rowsPerPage={rowsPerPage}
                page={page}
                onPageChange={handleChangePage}
                onRowsPerPageChange={handleChangeRowsPerPage}
            />
            <div className="pb-10"></div>
        </>
    );
  }