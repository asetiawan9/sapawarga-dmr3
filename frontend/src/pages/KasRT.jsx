import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { PiggyBank, ArrowUpRight, ArrowDownRight, Plus } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "../components/ui/dialog";
import { toast } from "sonner";
import { kasAPI } from "../lib/api";

const formatIDR = (n) => new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 }).format(n);

const KasRT = () => {
  const [kas, setKas] = useState({ saldoAwal: 0, pemasukan: 0, pengeluaran: 0, saldoAkhir: 0, transaksi: [] });
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ tanggal: new Date().toISOString().slice(0, 10), keterangan: "", jenis: "masuk", jumlah: "" });

  const load = () => kasAPI.get().then(setKas).catch(() => {});
  useEffect(() => { load(); }, []);

  const submit = async () => {
    if (!form.keterangan || !form.jumlah) { toast.error("Keterangan & jumlah wajib"); return; }
    try {
      await kasAPI.addTx({ ...form, jumlah: parseInt(form.jumlah, 10) });
      setForm({ tanggal: new Date().toISOString().slice(0, 10), keterangan: "", jenis: "masuk", jumlah: "" });
      setOpen(false);
      toast.success("Transaksi kas ditambahkan");
      load();
    } catch { toast.error("Gagal"); }
  };

  return (
    <div>
      <PageHeader title="Kas RT" subtitle="Laporan pemasukan dan pengeluaran kas warga" icon={PiggyBank}
        action={<Dialog open={open} onOpenChange={setOpen}><DialogTrigger asChild><Button className="brand-btn"><Plus className="h-4 w-4 mr-1" />Tambah Transaksi</Button></DialogTrigger>
          <DialogContent><DialogHeader><DialogTitle>Transaksi Kas Baru</DialogTitle></DialogHeader>
            <div className="space-y-3">
              <div><Label>Tanggal</Label><Input type="date" value={form.tanggal} onChange={(e) => setForm({ ...form, tanggal: e.target.value })} /></div>
              <div><Label>Keterangan</Label><Input value={form.keterangan} onChange={(e) => setForm({ ...form, keterangan: e.target.value })} /></div>
              <div className="grid grid-cols-2 gap-3">
                <div><Label>Jenis</Label><Select value={form.jenis} onValueChange={(v) => setForm({ ...form, jenis: v })}><SelectTrigger><SelectValue /></SelectTrigger><SelectContent><SelectItem value="masuk">Pemasukan</SelectItem><SelectItem value="keluar">Pengeluaran</SelectItem></SelectContent></Select></div>
                <div><Label>Jumlah (Rp)</Label><Input type="number" value={form.jumlah} onChange={(e) => setForm({ ...form, jumlah: e.target.value })} /></div>
              </div>
            </div>
            <DialogFooter><Button variant="outline" onClick={() => setOpen(false)}>Batal</Button><Button onClick={submit} className="brand-btn">Simpan</Button></DialogFooter>
          </DialogContent></Dialog>}
      />
      <div className="grid md:grid-cols-4 gap-4 mb-6">
        <Card><CardContent className="p-5"><div className="text-xs text-slate-500 font-semibold">SALDO AWAL</div><div className="text-xl font-extrabold text-slate-800 mt-1">{formatIDR(kas.saldoAwal)}</div></CardContent></Card>
        <Card className="border-emerald-100"><CardContent className="p-5"><div className="text-xs text-emerald-700 font-semibold">PEMASUKAN</div><div className="text-xl font-extrabold text-emerald-700 mt-1">{formatIDR(kas.pemasukan)}</div></CardContent></Card>
        <Card className="border-red-100"><CardContent className="p-5"><div className="text-xs text-red-700 font-semibold">PENGELUARAN</div><div className="text-xl font-extrabold text-red-700 mt-1">{formatIDR(kas.pengeluaran)}</div></CardContent></Card>
        <Card className="border-amber-100"><CardContent className="p-5"><div className="text-xs text-amber-700 font-semibold">SALDO AKHIR</div><div className="text-xl font-extrabold text-amber-700 mt-1">{formatIDR(kas.saldoAkhir)}</div></CardContent></Card>
      </div>
      <Card><CardContent className="p-6">
        <h3 className="font-bold text-slate-800 mb-4" style={{ fontFamily: "Poppins, sans-serif" }}>Riwayat Transaksi</h3>
        <div className="space-y-2">
          {kas.transaksi.map((t) => (
            <div key={t.id} className="flex items-center gap-3 p-3 rounded-lg border border-slate-100 hover:bg-slate-50">
              <div className={`h-9 w-9 rounded-lg grid place-items-center ${t.jenis === "masuk" ? "bg-emerald-100 text-emerald-700" : "bg-red-100 text-red-700"}`}>{t.jenis === "masuk" ? <ArrowUpRight className="h-4 w-4" /> : <ArrowDownRight className="h-4 w-4" />}</div>
              <div className="flex-1"><div className="font-medium text-slate-800">{t.keterangan}</div><div className="text-xs text-slate-500">{t.tanggal}</div></div>
              <div className={`font-bold ${t.jenis === "masuk" ? "text-emerald-700" : "text-red-700"}`}>{t.jenis === "masuk" ? "+" : "-"}{formatIDR(t.jumlah)}</div>
            </div>
          ))}
        </div>
      </CardContent></Card>
    </div>
  );
};
export default KasRT;
