"use client"
import Image from "next/image";
import Link from 'next/link';
import HomeIcon from '@mui/icons-material/Home';
import AccountCircleIcon from '@mui/icons-material/AccountCircle';
import Tooltip from '@mui/material/Tooltip';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import { useAppDispatch } from '@/hooks/hooks';
import { logout } from '@/store/authSlice';
import { useState } from 'react'

export default function Navbar(){
    const dispatch = useAppDispatch();
    const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
    const open = Boolean(anchorEl);
    const handleClick = (event: React.MouseEvent<HTMLElement>) => {
        setAnchorEl(event.currentTarget);
      };
    const handleClose = () => {
        setAnchorEl(null);
      };

    const handleLogOut = () => {
        dispatch(logout());
    };

    const handleHomeRefresh = () => {
        window.location.assign("/index.html");   // prod
        // window.location.assign("/");                // localhost
        localStorage.removeItem("migrations");
    }
    return(
        <nav>
            <div className="h-24 w-screen bg-navy-blue text-white flex flex-row justify-between px-8 py-6">
                <div className="flex flex-row">
                    <Tooltip title="Home" arrow>
                        <div className="p-2 hover:bg-light-gold hover:rounded-full mr-8">
                            <HomeIcon fontSize="large" className="" onClick={handleHomeRefresh}/>
                        </div>
                    </Tooltip>
                    {/* <Image
                        src="/aws-logo.png"
                        alt="AWS Logo"
                        className="mr-4 mt-2 object-contain"
                        width={50}
                        height={50}
                        priority
                    /> */}
                    {/* TODO: Add Secondary Logo Image */}
                    {/* <Image
                        src={"/" + Constants.CUSTOMER_LOGO_IMG}
                        alt= {Constants.CUSTOMER_NAME + "Logo"}
                        className="object-contain"
                        width={50}
                        height={50}
                        priority
                    /> */}
                </div>
            <div className="flex flex-row">
                <Link href="/reports.html">
                    <button className="bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-4 px-16 rounded-full mr-6 h-14">KickStart Reports</button>
                </Link>
                <Tooltip title="Profile" arrow>
                    <div className="p-2 hover:bg-light-gold hover:rounded-full mr-4" onClick={handleClick}>
                        <AccountCircleIcon fontSize="large" className=""/>
                    </div>
                </Tooltip>
                <Menu
                    anchorEl={anchorEl}
                    id="account-menu"
                    open={open}
                    onClose={handleClose}
                    onClick={handleClose}
                    PaperProps={{
                    elevation: 0,
                    sx: {
                        overflow: 'visible',
                        filter: 'drop-shadow(0px 2px 8px rgba(0,0,0,0.32))',
                        mt: 1.5,
                        '& .MuiAvatar-root': {
                        width: 32,
                        height: 32,
                        ml: -0.5,
                        mr: 1,
                        },
                        '&:before': {
                        content: '""',
                        display: 'block',
                        position: 'absolute',
                        top: 0,
                        right: 14,
                        width: 10,
                        height: 10,
                        bgcolor: 'background.paper',
                        transform: 'translateY(-50%) rotate(45deg)',
                        zIndex: 0,
                        },
                    },
                    }}
                    transformOrigin={{ horizontal: 'right', vertical: 'top' }}
                    anchorOrigin={{ horizontal: 'right', vertical: 'bottom' }}
                >
                    <MenuItem onClick={handleLogOut}>
                        Logout
                    </MenuItem>
                </Menu>
            </div>
        </div>
      </nav>
    )
}