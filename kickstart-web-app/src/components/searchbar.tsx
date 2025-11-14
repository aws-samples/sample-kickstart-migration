"use client"
import {useState} from 'react';
import TextField from '@mui/material/TextField';
import SearchIcon from '@mui/icons-material/Search';
import InputAdornment from '@mui/material/InputAdornment';
import Button from '@mui/material/Button';

interface SearchbarConfig {
    placeholderText: string;
    value: string;
    css: string;
}

export default function Searchbar(props: SearchbarConfig){
    const [searchResult, setSearchResult] = useState('');

    const handleSearchResult = (event: any) => {
        setSearchResult(event.target.value);
    };

    const handleSearchSubmission = (event:any) => {
        event.preventDefault();
       
        let results = searchResult.split(", ");

        window.location.replace("/viewStatus.html");    // prod
        // window.location.replace("/viewStatus");            // localhost
        localStorage.setItem("migrationsViewStatus", JSON.stringify(results));
        localStorage.setItem("searchView", "true");
    };

    return(
        <>
            <TextField
                placeholder={props.placeholderText}
                value = {searchResult}
                onChange = {handleSearchResult}
                InputProps={{
                startAdornment: (
                    <InputAdornment position="start">
                        <SearchIcon />
                    </InputAdornment>
                ),
                }}
                variant="outlined"
                className={props.css}
            />
            <Button 
                className={searchResult === '' ? "ml-4 mt-8 bg-grey-disabled text-navy-blue font-medium text-sm" : "ml-4 mt-8 bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm"} 
                component="label" 
                variant="contained" 
                disabled = {searchResult === '' ? true : false} 
                onClick={handleSearchSubmission}
                sx={{ height: '56px', minHeight: '56px' }}
            >
                SEARCH
            </Button>
        </>
    )
}
