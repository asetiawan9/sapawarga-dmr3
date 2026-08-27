import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { Users, Search, Mail, Phone, Home, Plus, Edit3, Trash2 } from "lucide-react";
import { Card, CardContent } from "../components/ui/card";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Button } from "../components/ui/button";
import { Badge } from "../components/ui/badge";
import { Avatar, AvatarFallback } from "../components/ui/avatar";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from "../components/ui/dialog";
import { usersAPI, blokAPI } from "../lib/api";
import { useApp } from "../context/AppContext";
import { toast } from "sonner";

const emptyForm = { name: "", email: "", password: "warga123", role: "warga", phone: "", blok: "", status: "active" };

const DataWarga = () => {
  const { user } = useApp();
  const canManage = user.role === "admin" || user.role === "super_admin";
  const [users, setUsers] = useState([]);
  const [bloks, setBloks] = useState([]);
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);

  const load = () => usersAPI.list().then(setUsers).catch(() => {});
  useEffect(() => {
    load();
    blokAPI.list().then(setBloks).catch(() => {});
  }, []);

  const warga = users.filter((u) => u.role === "warga");
  const filtered = warga.filter((u) => (u.name + (u.blok || "") + (u.email || "")).toLowerCase().includes(q.toLowerCase()));

  const openNew = () => { setEditing(null); setForm(emptyForm); setOpen(true); };
  const openEdit = (u) => { setEditing(u); setForm({ name: u.name, email: u.email, password: "", role: u.role, phone: u.phone || "", blok: u.blok || "", status: u.status }); setOpen(true); };

  const submit = async () => {
    if (!form.name || !form.email || (!editing && !form.password)) { toast.error("Nama, email, password wajib"); return; }
    try {
      if (editing) {
        const patch = { ...form };
        if (!patch.password) delete patch.password;
        await usersAPI.update(editing.id, patch);
        toast.success("Warga diperbarui");
      } else {
        await usersAPI.create({ ...form, role: "warga" });
        toast.success("Warga berhasil ditambahkan");
      }
      setOpen(false);
      load();
    } catch (e) { toast.error(e.response?.data?.detail || "Gagal"); }
  };

  const remove = async (id) => {
    if (!window.confirm("Hapus data warga ini?")) return;
    try { await usersAPI.remove(id); toast.success("Warga dihapus"); load(); } catch (e) { toast.error(e.response?.data?.detail || "Gagal"); }
  };

  return (
    <div>
      <PageHeader title="Data Warga" subtitle={`Total ${warga.length} warga terdaftar`} icon={Users}
        action={canManage && (
          <Dialog open={open} onOpenChange={setOpen}>
            <DialogTrigger asChild><Button className="brand-btn" onClick={openNew}><Plus className="h-4 w-4 mr-1" />Tambah Warga</Button></DialogTrigger>
            <DialogContent>
              <DialogHeader><DialogTitle>{editing ? "Edit Warga" : "Tambah Warga Baru"}</DialogTitle></DialogHeader>
              <div className="space-y-3">
                <div><Label>Nama Lengkap</Label><Input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Contoh: Budi Santoso" /></div>
                <div className="grid grid-cols-2 gap-3">
                  <div><Label>Email (untuk login)</Label><Input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="nama@dmr.id" /></div>
                  <div><Label>{editing ? "Password (kosong = tidak diubah)" : "Password"}</Label><Input value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} /></div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div><Label>No. HP</Label><Input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} placeholder="0812-xxxx-xxxx" /></div>
                  <div><Label>Blok</Label>
                    <Select value={form.blok} onValueChange={(v) => setForm({ ...form, blok: v })}>
                      <SelectTrigger><SelectValue placeholder="Pilih Blok" /></SelectTrigger>
                      <SelectContent className="max-h-[300px]">{bloks.map((b) => <SelectItem key={b.blok} value={b.blok}>{b.blok}</SelectItem>)}</SelectContent>
                    </Select>
                  </div>
                </div>
                <div><Label>Status</Label>
                  <Select value={form.status} onValueChange={(v) => setForm({ ...form, status: v })}>
                    <SelectTrigger><SelectValue /></SelectTrigger>
                    <SelectContent><SelectItem value="active">Aktif</SelectItem><SelectItem value="pending">Menunggu Verifikasi</SelectItem><SelectItem value="suspended">Suspended</SelectItem></SelectContent>
                  </Select>
                </div>
              </div>
              <DialogFooter><Button variant="outline" onClick={() => setOpen(false)}>Batal</Button><Button onClick={submit} className="brand-btn">{editing ? "Simpan" : "Tambah"}</Button></DialogFooter>
            </DialogContent>
          </Dialog>
        )}
      />
      <div className="relative mb-4 max-w-md"><Search className="h-4 w-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" /><Input placeholder="Cari nama / blok / email..." className="pl-9" value={q} onChange={(e) => setQ(e.target.value)} /></div>
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((u) => (
          <Card key={u.id} className="card-hover"><CardContent className="p-5">
            <div className="flex items-center gap-3 mb-3">
              <Avatar className="h-12 w-12"><AvatarFallback className="brand-gradient text-white font-bold">{u.name.split(" ").map(s => s[0]).slice(0, 2).join("")}</AvatarFallback></Avatar>
              <div className="flex-1 min-w-0">
                <div className="font-bold text-slate-800 truncate">{u.name}</div>
                <div className="flex gap-1 mt-0.5">
                  <Badge variant="secondary" className="bg-emerald-100 text-emerald-800 hover:bg-emerald-100 text-xs">Warga</Badge>
                  {u.status !== "active" && <Badge variant="secondary" className="bg-amber-100 text-amber-800 hover:bg-amber-100 text-xs">{u.status}</Badge>}
                </div>
              </div>
              {canManage && <div className="flex"><Button size="sm" variant="ghost" onClick={() => openEdit(u)}><Edit3 className="h-4 w-4" /></Button>{user.role === "super_admin" && <Button size="sm" variant="ghost" onClick={() => remove(u.id)} className="text-red-600 hover:text-red-700"><Trash2 className="h-4 w-4" /></Button>}</div>}
            </div>
            <div className="space-y-1.5 text-sm text-slate-600">
              <div className="flex items-center gap-2"><Home className="h-4 w-4 text-slate-400" />Blok <b className="text-slate-800">{u.blok || "-"}</b></div>
              <div className="flex items-center gap-2"><Mail className="h-4 w-4 text-slate-400" /><span className="truncate">{u.email}</span></div>
              <div className="flex items-center gap-2"><Phone className="h-4 w-4 text-slate-400" />{u.phone || "-"}</div>
            </div>
          </CardContent></Card>
        ))}
        {filtered.length === 0 && <div className="col-span-full text-center py-10 text-slate-400">Belum ada data warga</div>}
      </div>
    </div>
  );
};
export default DataWarga;
