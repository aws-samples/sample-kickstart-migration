"use client"
import CardContent from '@mui/material/CardContent';
import Typography from '@mui/material/Typography';
import BackButton from '@/components/backbutton';

const handleMigrationStatusReport = () => {
    window.open("/reports/download/applicationMigrationStatus.html", '_blank'); 
};

export default function ReportsCard(){
    return(
        <>
            <CardContent className="bg-light-grey">
                <span className="flex flex-row justify-between px-4">
                    <div className="flex flex-row">
                        <Typography variant="h5" className="pt-4 pr-2">KickStart Reports</Typography>
                    </div>
                </span>
            </CardContent>
            <CardContent>
                <div className="pl-8">
                    <Typography variant="h6" className="py-4">Here you can view reports from the AWS KickStart Tool.</Typography>
                    <div className="flex flex-row">
                        <p className="basis-1/2">Application Migration Status Report</p>
                        <button onClick={handleMigrationStatusReport} className="bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded">
                            DOWNLOAD
                        </button>
                    </div>
                    <br/>
                    <br/>

                    <BackButton/>
                </div>
            </CardContent>
        </>
    );
}