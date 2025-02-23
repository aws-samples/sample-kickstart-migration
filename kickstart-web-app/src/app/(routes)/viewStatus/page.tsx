import MigrationFormCollection from '@/components/migrationformcollection';
import Typography from '@mui/material/Typography';
import BackButton from '@/components/backbutton';

export default function Home() {
  return (
    <main className="w-full">
        <Typography variant="h5" className="pb-6 pt-12 pl-20">View Application Data</Typography>
        <MigrationFormCollection dataStoreName='migrationsViewStatus'/>
        <div className="mt-4 ml-16">
          <BackButton/>
        </div>
    </main>
  )
}
