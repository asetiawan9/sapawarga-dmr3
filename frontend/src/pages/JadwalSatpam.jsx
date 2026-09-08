import React, { useEffect, useMemo, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { ShieldCheck, Sun, Moon, Edit3, RefreshCw, Users as UsersIcon, X, FileText, FileSpreadsheet, FileDown, ClipboardList } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { Badge } from "../components/ui/badge";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from "../components/ui/dialog";
import { Textarea } from "../components/ui/textarea";
import { useApp } from "../context/AppContext";
import { satpamAPI } from "../lib/api";
import { exportToExcel, exportToPDF, exportToWord } from "../lib/exportUtils";
import LaporanKegiatanDialog from "../components/LaporanKegiatanDialog";
import { getWIBParts } from "../components/WIBClock";
import { toast } from "sonner";

const BULAN_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];
const HARI_ID = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"];

const MONTH_OPTIONS = (() => {
  const arr = [];
  // Aug 2025 - Dec 2026
  for (let m = 8; m <= 12; m++) arr.push({ value: `2025-${String(m).padStart(2, "0")}`, label: `${BULAN_ID[m - 1]} 2025` });
  for (let m = 1; m <= 12; m++) arr.push({ value: `2026-${String(m).padStart(2, "0")}`, label: `${BULAN_ID[m - 1]} 2026` });
  return arr;
})();

const currentMonthValue = () => {
  const p = getWIBParts();
  const mIdx = BULAN_ID.indexOf(p.bulan) + 1;
  return `${p.tahun}-${String(mIdx).padStart(2, "0")}`;
};

const parseTanggal = (iso) => {
  const [y, m, d] = iso.split("-").map((n) => parseInt(n, 10));
  const dt = new Date(y, m - 1, d);
  return {
    hari: HARI_ID[dt.getDay()],
    tanggalNum: d,
    bulan: BULAN_ID[m - 1],
    tahun: y,
    dow: dt.getDay(),
  };
};

const GroupColor = { G1: "bg-emerald-100 text-emerald-800 border-emerald-200", G2: "bg-blue-100 text-blue-800 border-blue-200", G3: "bg-amber-100 text-amber-800 border-amber-200" };

const JadwalSatpam = () => {
  const { user } = useApp();
  const canEdit = user.role === "admin" || user.role === "super_admin";
  const [items, setItems] = useState([]);
  const [groups, setGroups] = useState({});
  const [bulan, setBulan] = useState(() => {
    const cur = currentMonthValue();
    return MONTH_OPTIONS.find((m) => m.value === cur) ? cur : "2025-08";
  });
  const [loading, setLoading] = useState(false);
  const [editOpen, setEditOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({});
  const [lapPrefill, setLapPrefill] = useState(null);

  const load = () => {
    setLoading(true);
    satpamAPI.list(bulan).then((rows) => { setItems(rows); setLoading(false); }).catch(() => setLoading(false));
  };
  useEffect(() => { satpamAPI.groups().then(setGroups).catch(() => {}); }, []);
  useEffect(() => { load(); }, [bulan]);

  // Group by date
  const grouped = useMemo(() => {
    const map = {};
    for (const it of items) {
      if (!map[it.tanggal]) map[it.tanggal] = { pagi: null, malam: null };
      map[it.tanggal][it.shift] = it;
    }
    return Object.entries(map).sort(([a], [b]) => a.localeCompare(b));
  }, [items]);

  // Stats
  const stats = useMemo(() => {
    const counts = { G1: 0, G2: 0, G3: 0 };
    for (const it of items) counts[it.group_key] = (counts[it.group_key] || 0) + 1;
    return counts;
  }, [items]);

  const openEdit = (row) => {
    setEditing(row);
    setForm({
      group_key: row.group_key,
      personel1: row.personel[0] || "",
      personel2: row.personel[1] || "",
      catatan: row.catatan || "",
    });
    setEditOpen(true);
  };

  const applyGroup = (key) => {
    if (!groups[key]) return;
    setForm((f) => ({ ...f, group_key: key, personel1: groups[key].personel[0], personel2: groups[key].personel[1] }));
  };

  const saveEdit = async () => {
    if (!editing) return;
    try {
      const payload = {
        group_key: form.group_key,
        group_name: groups[form.group_key]?.nama || editing.group_name,
        personel: [form.personel1, form.personel2].filter(Boolean),
        catatan: form.catatan || "",
      };
      await satpamAPI.update(editing.id, payload);
      toast.success("Jadwal diperbarui");
      setEditOpen(false);
      load();
    } catch (e) { toast.error(e.response?.data?.detail || "Gagal"); }
  };

  const regenerate = async () => {
    if (!window.confirm("Ini akan MENGHAPUS semua jadwal dan membuat ulang (Agu 2025 - Des 2026). Lanjutkan?")) return;
    try {
      const res = await satpamAPI.generate();
      toast.success(`Berhasil generate ${res.count} shift`);
      load();
    } catch (e) { toast.error(e.response?.data?.detail || "Gagal"); }
  };

  const SHIFT_ORDER = { pagi: 0, malam: 1 };
  const bulanLabel = MONTH_OPTIONS.find((m) => m.value === bulan)?.label || bulan;
  const doExport = (kind) => {
    if (!items.length) { toast.error("Tidak ada jadwal untuk bulan ini"); return; }
    const sorted = [...items].sort((a, b) => a.tanggal.localeCompare(b.tanggal) || (SHIFT_ORDER[a.shift] ?? 9) - (SHIFT_ORDER[b.shift] ?? 9));
    const headers = ["Tanggal", "Hari", "Shift", "Jam", "Grup", "Personel", "Catatan"];
    const rows = sorted.map((s) => {
      const t = parseTanggal(s.tanggal);
      return [s.tanggal, t.hari, s.shift.toUpperCase(), s.jam, s.group_name || s.group_key, (s.personel || []).join(", "), s.catatan || ""];
    });
    const summary = [
      ["Bulan", bulanLabel],
      ["Total Shift", String(items.length)],
      ...["G1", "G2", "G3"].map((k) => [groups[k]?.nama || k, `${stats[k] || 0} shift`]),
    ];
    const title = `Jadwal Satpam — ${bulanLabel}`;
    const subtitle = "Rotasi 3 grup x 2 shift (Pagi/Malam) • Bahan laporan & pembayaran gaji • Warga DM Residence Garut";
    if (kind === "xlsx") exportToExcel({ filename: `jadwal-satpam-${bulan}.xlsx`, sheetName: `Satpam ${bulanLabel}`, headers, rows, summaryRows: summary });
    else if (kind === "pdf") exportToPDF({ filename: `jadwal-satpam-${bulan}.pdf`, title, subtitle, headers, rows, summary });
    else exportToWord({ filename: `jadwal-satpam-${bulan}.doc`, title, subtitle, headers, rows, summary });
    toast.success(`File ${kind.toUpperCase()} berhasil diunduh`);
  };

  return (
    <div>
      <PageHeader title="Jadwal Satpam" subtitle="Rotasi 3 grup × 2 shift (Pagi/Malam) di DM Residence" icon={ShieldCheck}
        action={user.role === "super_admin" && <Button variant="outline" onClick={regenerate}><RefreshCw className="h-4 w-4 mr-1" />Generate Ulang</Button>} />

      {/* Group info cards */}
      <div className="grid md:grid-cols-3 gap-4 mb-5">
        {["G1", "G2", "G3"].map((k) => {
          const g = groups[k];
          if (!g) return null;
          return (
            <Card key={k} className={`border-2 ${k === "G1" ? "border-emerald-200 bg-emerald-50/40" : k === "G2" ? "border-blue-200 bg-blue-50/40" : "border-amber-200 bg-amber-50/40"}`}>
              <CardContent className="p-5">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <div className={`h-9 w-9 rounded-lg grid place-items-center font-bold ${k === "G1" ? "bg-emerald-600 text-white" : k === "G2" ? "bg-blue-600 text-white" : "bg-amber-500 text-white"}`}>{k}</div>
                    <div className="font-bold text-slate-800">{g.nama}</div>
                  </div>
                  <Badge variant="secondary" className="bg-white/70">{stats[k] || 0} shift</Badge>
                </div>
                <div className="text-sm text-slate-600 space-y-1">
                  {g.personel.map((p) => (<div key={p} className="flex items-center gap-2"><UsersIcon className="h-3.5 w-3.5 text-slate-400" />{p}</div>))}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <div className="flex flex-wrap items-center gap-3 mb-4">
        <Label className="text-sm">Bulan:</Label>
        <Select value={bulan} onValueChange={setBulan}>
          <SelectTrigger className="w-[200px]"><SelectValue /></SelectTrigger>
          <SelectContent className="max-h-[300px]">{MONTH_OPTIONS.map((m) => <SelectItem key={m.value} value={m.value}>{m.label}</SelectItem>)}</SelectContent>
        </Select>
        <div className="text-xs text-slate-500">{grouped.length} hari, {items.length} shift</div>
        <div className="flex gap-1.5 ml-auto items-center" data-testid="satpam-export-bar">
          <span className="text-xs font-bold text-slate-700 hidden sm:inline">Unduh:</span>
          <Button variant="outline" size="sm" onClick={() => doExport("pdf")} data-testid="satpam-export-pdf"><FileText className="h-3.5 w-3.5 mr-1 text-rose-600" />PDF</Button>
          <Button variant="outline" size="sm" onClick={() => doExport("docx")} data-testid="satpam-export-docx"><FileDown className="h-3.5 w-3.5 mr-1 text-blue-600" />Word</Button>
          <Button variant="outline" size="sm" onClick={() => doExport("xlsx")} data-testid="satpam-export-xlsx"><FileSpreadsheet className="h-3.5 w-3.5 mr-1 text-emerald-600" />Excel</Button>
        </div>
      </div>

      {loading && <div className="text-center py-8 text-slate-400">Memuat...</div>}

      <div className="space-y-3">
        {grouped.map(([tanggal, shifts]) => {
          const t = parseTanggal(tanggal);
          const isWeekend = t.dow === 0 || t.dow === 6;
          return (
            <Card key={tanggal} className={`${isWeekend ? "border-amber-200 bg-amber-50/20" : "border-slate-200"} overflow-hidden`}>
              <CardContent className="p-0">
                <div className="grid md:grid-cols-[140px_1fr_1fr] items-stretch">
                  <div className={`p-4 flex flex-col justify-center items-center text-center ${isWeekend ? "bg-amber-100/50" : "bg-slate-50"}`}>
                    <div className="text-xs uppercase tracking-wider text-slate-500 font-semibold">{t.hari}</div>
                    <div className="text-3xl font-extrabold brand-text" style={{ fontFamily: "Poppins, sans-serif" }}>{t.tanggalNum}</div>
                    <div className="text-xs text-slate-500">{t.bulan} {t.tahun}</div>
                  </div>
                  {["pagi", "malam"].map((st) => {
                    const s = shifts[st];
                    if (!s) return <div key={st} className="p-4 text-slate-400 text-sm">-</div>;
                    return (
                      <div key={st} className={`p-4 border-l border-slate-100 ${st === "pagi" ? "" : "bg-slate-50/40"}`}>
                        <div className="flex items-center justify-between gap-2 mb-2">
                          <div className="flex items-center gap-2">
                            {st === "pagi" ? <Sun className="h-4 w-4 text-amber-500" /> : <Moon className="h-4 w-4 text-indigo-500" />}
                            <div className="font-bold text-sm uppercase text-slate-700">{st}</div>
                            <div className="text-xs text-slate-500">{s.jam} WIB</div>
                          </div>
                          <div className="flex items-center gap-1">
                            <span className={`text-xs px-2 py-0.5 rounded border font-semibold ${GroupColor[s.group_key] || ""}`}>{s.group_name}</span>
                            {canEdit && <button onClick={() => setLapPrefill({ tanggal, kategori: "satpam", petugas_nama: (s.personel || []).join(" & ") || s.group_name, jam: s.jam })} className="p-1 hover:bg-emerald-50 rounded" title="Buat Laporan Kegiatan" data-testid={`laporan-btn-${tanggal}-${st}`}><ClipboardList className="h-3.5 w-3.5 text-emerald-600" /></button>}
                            {canEdit && <button onClick={() => openEdit(s)} className="p-1 hover:bg-slate-100 rounded"><Edit3 className="h-3.5 w-3.5 text-slate-500" /></button>}
                          </div>
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {(s.personel || []).map((p) => (<Badge key={p} variant="secondary" className="bg-white border text-slate-700">{p}</Badge>))}
                        </div>
                        {s.catatan && <div className="text-xs text-slate-500 mt-2 italic">{s.catatan}</div>}
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          );
        })}
        {!loading && grouped.length === 0 && <div className="text-center py-10 text-slate-400">Belum ada jadwal untuk bulan ini</div>}
      </div>

      <Dialog open={editOpen} onOpenChange={setEditOpen}>
        <DialogContent>
          <DialogHeader><DialogTitle>Edit Jadwal — {editing ? `${editing.shift.toUpperCase()} ${editing.tanggal}` : ""}</DialogTitle></DialogHeader>
          <div className="space-y-3">
            <div>
              <Label className="mb-2 block">Pilih Group (mengisi otomatis personel)</Label>
              <div className="grid grid-cols-3 gap-2">
                {["G1", "G2", "G3"].map((k) => (
                  <button key={k} onClick={() => applyGroup(k)} className={`p-2 rounded-lg border-2 text-left text-xs ${form.group_key === k ? "border-emerald-500 shadow" : "border-slate-200 hover:border-emerald-300"}`}>
                    <div className="font-bold text-slate-800">{groups[k]?.nama || k}</div>
                    <div className="text-slate-500">{(groups[k]?.personel || []).join(", ")}</div>
                  </button>
                ))}
              </div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div><Label>Personel 1</Label><Input value={form.personel1 || ""} onChange={(e) => setForm({ ...form, personel1: e.target.value })} /></div>
              <div><Label>Personel 2</Label><Input value={form.personel2 || ""} onChange={(e) => setForm({ ...form, personel2: e.target.value })} /></div>
            </div>
            <div><Label>Catatan</Label><Textarea rows={2} value={form.catatan || ""} onChange={(e) => setForm({ ...form, catatan: e.target.value })} placeholder="Contoh: Mang Iki cuti, digantikan Fadil" /></div>
          </div>
          <DialogFooter><Button variant="outline" onClick={() => setEditOpen(false)}><X className="h-4 w-4 mr-1" />Batal</Button><Button onClick={saveEdit} className="brand-btn">Simpan</Button></DialogFooter>
        </DialogContent>
      </Dialog>

      <LaporanKegiatanDialog open={!!lapPrefill} onOpenChange={() => setLapPrefill(null)} prefill={lapPrefill} />
    </div>
  );
};

export default JadwalSatpam;
