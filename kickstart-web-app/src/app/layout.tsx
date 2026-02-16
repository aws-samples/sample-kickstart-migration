import type { Metadata } from 'next';
import Navbar from '@/components/navbar';
import './globals.css';
import { StoreProvider } from '@/store/storeProvider';
import SignIn from '@/components/signin';
import '@aws-amplify/ui-react/styles.css';

export const metadata: Metadata = {
  title: 'KickStart Migration',
  description: 'KickStart Migration Web Application',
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
