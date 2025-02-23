"use client"

export default function BackButton(){
    const handleBack = () => {
        window.location.assign("/index.html");   // prod
        // window.location.assign("/");                // localhost
    };

    return(
        <button onClick={handleBack} className="bg-amzn-gold hover:bg-light-gold text-navy-blue font-medium text-sm py-2.5 px-6 rounded">
            BACK
        </button>
    );
}