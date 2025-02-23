import Card from '@mui/material/Card';
import MainPageCard from "@/components/mainpage";

export default function Home() {
  return (
    <main className="w-full">
      <Card className="mx-16 my-10" sx={{ minWidth: 275 }}>
        <MainPageCard/>
      </Card>
    </main>
  )
}
