import type { Metadata } from 'next';
import Navbar from '@/components/navbar';
import './globals.css';
import { StoreProvider } from '@/store/storeProvider';
import SignIn from '@/components/signin';
import '@aws-amplify/ui-react/styles.css';

export const metadata: Metadata = {
  title: 'AWS KickStart',
  description: 'AWS KickStart Web Application',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <StoreProvider>
      <html lang="en">
        <body>
          <SignIn>
            <Navbar/>
            {children}
          </SignIn>
        </body> 
      </html>
    </StoreProvider>
  )
}
