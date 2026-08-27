import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { CalendarDays, MapPin, Clock, User } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { kegiatanAPI } from "../lib/api";

const Kegiatan = () => {
  const [items, setItems] = useState([]);
  useEffect(() => { kegiatanAPI.list().then(setItems).catch(() => {}); }, []);
  return (
    <div>
      <PageHeader title="Kegiatan" subtitle="Agenda kegiatan warga DM Residence" icon={CalendarDays} />
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
        {items.map((k) => (
          <Card key={k.id} className="card-hover overflow-hidden">
            {k.image && <img src={k.image} alt={k.nama} className="w-full h-44 object-cover" />}
            <CardContent className="p-5">
              <h3 className="font-bold text-slate-800 mb-2" style={{ fontFamily: "Poppins, sans-serif" }}>{k.nama}</h3>
              <div className="space-y-1.5 text-sm text-slate-600">
                <div className="flex items-center gap-2"><CalendarDays className="h-4 w-4 text-emerald-600" />{k.tanggal}</div>
                <div className="flex items-center gap-2"><Clock className="h-4 w-4 text-emerald-600" />{k.jam} WIB</div>
                <div className="flex items-center gap-2"><MapPin className="h-4 w-4 text-emerald-600" />{k.lokasi}</div>
                <div className="flex items-center gap-2"><User className="h-4 w-4 text-emerald-600" />PJ: {k.pj}</div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};
export default Kegiatan;
