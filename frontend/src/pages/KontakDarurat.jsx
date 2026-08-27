import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { PhoneCall, Shield, Siren, Flame, Ambulance, Zap, Droplet, UserCog, Phone } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { kontakAPI } from "../lib/api";

const ICON = { UserCog, Shield, Siren, Flame, Ambulance, Zap, Droplet };

const KontakDarurat = () => {
  const [items, setItems] = useState([]);
  useEffect(() => { kontakAPI.list().then(setItems).catch(() => {}); }, []);
  return (
    <div>
      <PageHeader title="Kontak Darurat" subtitle="Hubungi cepat saat situasi darurat" icon={PhoneCall} />
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.map((k) => {
          const Icon = ICON[k.icon] || Phone;
          return (
            <a key={k.id} href={`tel:${k.nomor.replace(/[^0-9]/g, "")}`} className="block">
              <Card className="card-hover"><CardContent className="p-5 flex items-center gap-4">
                <div className="h-14 w-14 rounded-2xl brand-gradient text-white grid place-items-center shadow-md shrink-0"><Icon className="h-6 w-6" /></div>
                <div className="flex-1 min-w-0"><div className="text-xs uppercase tracking-wide text-slate-500 font-semibold">{k.kategori}</div><div className="font-bold text-slate-800">{k.nama}</div><div className="text-sm text-emerald-700 font-mono">{k.nomor}</div></div>
              </CardContent></Card>
            </a>
          );
        })}
      </div>
    </div>
  );
};
export default KontakDarurat;
