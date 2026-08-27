import React from "react";
import { PageHeader } from "./Pengumuman";
import { PiggyBank, ArrowUpRight, ArrowDownRight } from "lucide-react";
import { MOCK_KAS } from "../mock/mock";
import { Card, CardContent } from "../components/ui/card";
import { Badge } from "../components/ui/badge";

const formatIDR = (n) => new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 }).format(n);

const KasRT = () => (
  <div>
    <PageHeader title="Kas RT" subtitle="Laporan pemasukan dan pengeluaran kas warga" icon={PiggyBank} />
    <div className="grid md:grid-cols-4 gap-4 mb-6">
      <Card><CardContent className="p-5"><div className="text-xs text-slate-500 font-semibold">SALDO AWAL</div><div className="text-xl font-extrabold text-slate-800 mt-1">{formatIDR(MOCK_KAS.saldoAwal)}</div></CardContent></Card>
      <Card className="border-emerald-100"><CardContent className="p-5"><div className="text-xs text-emerald-700 font-semibold">PEMASUKAN</div><div className="text-xl font-extrabold text-emerald-700 mt-1">{formatIDR(MOCK_KAS.pemasukan)}</div></CardContent></Card>
      <Card className="border-red-100"><CardContent className="p-5"><div className="text-xs text-red-700 font-semibold">PENGELUARAN</div><div className="text-xl font-extrabold text-red-700 mt-1">{formatIDR(MOCK_KAS.pengeluaran)}</div></CardContent></Card>
      <Card className="border-amber-100"><CardContent className="p-5"><div className="text-xs text-amber-700 font-semibold">SALDO AKHIR</div><div className="text-xl font-extrabold text-amber-700 mt-1">{formatIDR(MOCK_KAS.saldoAkhir)}</div></CardContent></Card>
    </div>
    <Card><CardContent className="p-6">
      <h3 className="font-bold text-slate-800 mb-4" style={{ fontFamily: "Poppins, sans-serif" }}>Riwayat Transaksi</h3>
      <div className="space-y-2">
        {MOCK_KAS.transaksi.map((t) => (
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
export default KasRT;
