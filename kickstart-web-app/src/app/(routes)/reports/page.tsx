import Card from '@mui/material/Card';
import ReportsCard from "@/components/reports";
 
export default function Home() {
  return (
    <main className="w-full">
      <Card className="mx-16 my-10" sx={{ minWidth: 275 }}>
        <ReportsCard />
      </Card>
    </main>
  )
}
