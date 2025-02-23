"use client"
import RefreshIcon from '@mui/icons-material/Refresh';

export default function RefreshButton(){
    const handleRefresh = () => {
        window.location.reload();
    };

    return(
        <button onClick={handleRefresh} className="bg-transparent hover:bg-blue-500 text-blue-700 mb-4 font-medium hover:text-white py-1 px-4 border border-black hover:border-transparent mt-2 rounded">
            <RefreshIcon color="action" sx={{ fontSize: 25 }}/>
        </button>
    );
}