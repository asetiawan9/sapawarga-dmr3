import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { Store, Phone, MapPin } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { Badge } from "../components/ui/badge";
import { Button } from "../components/ui/button";
import { umkmAPI } from "../lib/api";

const UMKM = () => {
  const [items, setItems] = useState([]);
  useEffect(() => { umkmAPI.list().then(setItems).catch(() => {}); }, []);
  return (
    <div>
      <PageHeader title="UMKM Warga" subtitle="Dukung UMKM tetangga sekitar Anda" icon={Store} />
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
        {items.map((u) => (
          <Card key={u.id} className="card-hover overflow-hidden">
            {u.image && <img src={u.image} alt={u.nama} className="w-full h-40 object-cover" />}
            <CardContent className="p-5">
              <Badge variant="secondary" className="bg-amber-100 text-amber-800 hover:bg-amber-100 mb-2">{u.kategori}</Badge>
              <h3 className="font-bold text-slate-800" style={{ fontFamily: "Poppins, sans-serif" }}>{u.nama}</h3>
              <p className="text-xs text-slate-500 mb-2">oleh {u.pemilik}</p>
              <p className="text-sm text-slate-600 line-clamp-2">{u.deskripsi}</p>
              <div className="flex items-center gap-3 text-xs text-slate-500 mt-3"><span className="flex items-center gap-1"><MapPin className="h-3.5 w-3.5" />{u.blok}</span></div>
              <Button className="w-full mt-3 brand-btn" size="sm"><Phone className="h-4 w-4 mr-2" />{u.kontak}</Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};
export default UMKM;
