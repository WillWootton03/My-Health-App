
export default function Navbar() {
return (
    <>
        <header>
            <div className="relative flex w-full h-24 justify-center py-1 px-1">
                <nav className='relative bg-purple-400 h-full w-full flex flex-row gap-x-5 items-center px-3 py-3 rounded-2xl'>
                    <div className="w-full h-full flex flex-row justify-between">
                        <a href="/" className="w-fit h-full">
                            <img src="/static/wide-world-ck-logo-crop.png" className="w-full h-full"></img>
                        </a>
                        <a href="/" className="w-fit h-full">
                            <img src="/static/placeholder-profile.png" className="w-full h-full"></img>
                        </a>
                    </div>
                </nav>
            </div>
        </header>
    </>
    );
};
