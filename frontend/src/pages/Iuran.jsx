import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { Wallet, CheckCircle2, XCircle, Search } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Badge } from "../components/ui/badge";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Button } from "../components/ui/button";
import { toast } from "sonner";
import { useApp } from "../context/AppContext";
import { iuranAPI } from "../lib/api";

const formatIDR = (n) => new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 }).format(n);

const Iuran = () => {
  const { user } = useApp();
  const [items, setItems] = useState([]);
  const [q, setQ] = useState("");
  const [bulan, setBulan] = useState("all");

  const load = () => iuranAPI.list().then(setItems).catch(() => {});
  useEffect(() => { load(); }, []);

  const filtered = items.filter((i) => {
    const okQ = i.warga.toLowerCase().includes(q.toLowerCase()) || i.blok.toLowerCase().includes(q.toLowerCase());
    const okB = bulan === "all" || i.bulan === bulan;
    return okQ && okB;
  });
  const totalLunas = filtered.filter((i) => i.status === "lunas").reduce((s, i) => s + i.jumlah, 0);
  const totalBelum = filtered.filter((i) => i.status === "belum").reduce((s, i) => s + i.jumlah, 0);

  const bayar = async (id) => {
    try {
      await iuranAPI.update(id, { status: "lunas", tanggal: new Date().toISOString().slice(0, 10), metode: "Transfer" });
      toast.success("Iuran ditandai LUNAS");
      load();
    } catch { toast.error("Gagal update"); }
  };

  return (
    <div>
      <PageHeader title="Iuran Warga" subtitle="Kelola pembayaran iuran bulanan warga" icon={Wallet} />
      <div className="grid md:grid-cols-3 gap-4 mb-5">
        <Card className="border-emerald-100"><CardContent className="p-5"><div className="text-xs text-slate-500 font-semibold">TOTAL LUNAS</div><div className="text-2xl font-extrabold text-emerald-700 mt-1">{formatIDR(totalLunas)}</div></CardContent></Card>
        <Card className="border-red-100"><CardContent className="p-5"><div className="text-xs text-slate-500 font-semibold">BELUM LUNAS</div><div className="text-2xl font-extrabold text-red-600 mt-1">{formatIDR(totalBelum)}</div></CardContent></Card>
        <Card className="border-amber-100"><CardContent className="p-5"><div className="text-xs text-slate-500 font-semibold">TARGET / KK</div><div className="text-2xl font-extrabold text-amber-600 mt-1">Rp 150.000</div></CardContent></Card>
      </div>
      <div className="flex flex-wrap gap-2 mb-4">
        <div className="relative flex-1 min-w-[200px]"><Search className="h-4 w-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" /><Input placeholder="Cari warga / blok..." className="pl-9" value={q} onChange={(e) => setQ(e.target.value)} /></div>
        <Select value={bulan} onValueChange={setBulan}>
          <SelectTrigger className="w-[180px]"><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Semua Bulan</SelectItem>
            <SelectItem value="Juli 2025">Juli 2025</SelectItem>
            <SelectItem value="Juni 2025">Juni 2025</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <Card className="border-slate-100 overflow-hidden">
        <div className="overflow-x-auto"><table className="w-full text-sm">
          <thead className="bg-slate-50 text-slate-600 text-xs uppercase"><tr>
            <th className="text-left p-3">Warga</th><th className="text-left p-3">Blok</th><th className="text-left p-3">Bulan</th><th className="text-right p-3">Jumlah</th><th className="text-center p-3">Status</th><th className="text-left p-3">Metode</th><th className="text-right p-3">Aksi</th>
          </tr></thead>
          <tbody>
            {filtered.map((i) => (
              <tr key={i.id} className="border-t border-slate-100 hover:bg-emerald-50/30">
                <td className="p-3 font-medium text-slate-800">{i.warga}</td>
                <td className="p-3 text-slate-600">{i.blok}</td>
                <td className="p-3 text-slate-600">{i.bulan}</td>
                <td className="p-3 text-right font-semibold">{formatIDR(i.jumlah)}</td>
                <td className="p-3 text-center">{i.status === "lunas" ? <Badge className="bg-emerald-100 text-emerald-800 hover:bg-emerald-100"><CheckCircle2 className="h-3 w-3 mr-1" />Lunas</Badge> : <Badge className="bg-red-100 text-red-700 hover:bg-red-100"><XCircle className="h-3 w-3 mr-1" />Belum</Badge>}</td>
                <td className="p-3 text-slate-600">{i.metode}</td>
                <td className="p-3 text-right">{i.status === "belum" && user.role !== "warga" && <Button size="sm" className="brand-btn" onClick={() => bayar(i.id)}>Tandai Lunas</Button>}</td>
              </tr>
            ))}
          </tbody>
        </table></div>
      </Card>
    </div>
  );
};
export default Iuran;
