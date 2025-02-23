import Downloader from "@/components/downloader";
import Config from '@/config/config';

export default function Home() {
  return (
    <main className="w-full">
        <Downloader apiUrl= {Config.BASE_API_URL + "/reports/migrationStatus"} reportName={"Application Migration Status"}/>
    </main>
  )
}
