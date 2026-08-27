import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { Users, Search, Mail, Phone, Home } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Badge } from "../components/ui/badge";
import { Avatar, AvatarFallback } from "../components/ui/avatar";
import { usersAPI } from "../lib/api";

const DataWarga = () => {
  const [users, setUsers] = useState([]);
  const [q, setQ] = useState("");
  useEffect(() => { usersAPI.list().then(setUsers).catch(() => {}); }, []);
  const warga = users.filter((u) => u.role === "warga");
  const filtered = warga.filter((u) => u.name.toLowerCase().includes(q.toLowerCase()) || u.blok.toLowerCase().includes(q.toLowerCase()));

  return (
    <div>
      <PageHeader title="Data Warga" subtitle={`Total ${warga.length} warga terdaftar`} icon={Users} />
      <div className="relative mb-4 max-w-md"><Search className="h-4 w-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" /><Input placeholder="Cari nama / blok..." className="pl-9" value={q} onChange={(e) => setQ(e.target.value)} /></div>
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((u) => (
          <Card key={u.id} className="card-hover"><CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <Avatar className="h-12 w-12"><AvatarFallback className="brand-gradient text-white font-bold">{u.name.split(" ").map(s=>s[0]).slice(0,2).join("")}</AvatarFallback></Avatar>
              <div className="flex-1 min-w-0"><div className="font-bold text-slate-800 truncate">{u.name}</div><Badge variant="secondary" className="bg-emerald-100 text-emerald-800 hover:bg-emerald-100 text-xs">Warga</Badge></div>
            </div>
            <div className="space-y-1.5 text-sm text-slate-600">
              <div className="flex items-center gap-2"><Home className="h-4 w-4 text-slate-400" />Blok {u.blok}</div>
              <div className="flex items-center gap-2"><Mail className="h-4 w-4 text-slate-400" /><span className="truncate">{u.email}</span></div>
              <div className="flex items-center gap-2"><Phone className="h-4 w-4 text-slate-400" />{u.phone}</div>
            </div>
          </CardContent></Card>
        ))}
      </div>
    </div>
  );
};
export default DataWarga;
