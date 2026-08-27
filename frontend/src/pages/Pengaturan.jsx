import React, { useState } from "react";
import { PageHeader } from "./Pengumuman";
import { Settings, Image as ImageIcon, Palette, Type, RotateCcw, Save } from "lucide-react";
import { useApp } from "../context/AppContext";
import { Card, CardContent } from "../components/ui/card";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Textarea } from "../components/ui/textarea";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "../components/ui/tabs";
import { toast } from "sonner";

const PRESETS = [
  { name: "Emerald & Gold", primary: "#047857", primaryDark: "#065f46", accent: "#f59e0b" },
  { name: "Ocean Blue", primary: "#0369a1", primaryDark: "#075985", accent: "#38bdf8" },
  { name: "Sunset Orange", primary: "#c2410c", primaryDark: "#9a3412", accent: "#fbbf24" },
  { name: "Royal Purple", primary: "#6d28d9", primaryDark: "#5b21b6", accent: "#f472b6" },
  { name: "Forest Teal", primary: "#0f766e", primaryDark: "#115e59", accent: "#facc15" },
  { name: "Merah Maroon", primary: "#b91c1c", primaryDark: "#991b1b", accent: "#facc15" },
];

const Pengaturan = () => {
  const { theme, updateTheme, resetTheme } = useApp();
  const [local, setLocal] = useState(theme);
  const [logoPreview, setLogoPreview] = useState(theme.logo);

  const handleFile = (e, key) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.size > 2 * 1024 * 1024) { toast.error("Ukuran gambar maksimal 2MB"); return; }
    const reader = new FileReader();
    reader.onload = (ev) => {
      setLocal((l) => ({ ...l, [key]: ev.target.result }));
      if (key === "logo") setLogoPreview(ev.target.result);
    };
    reader.readAsDataURL(file);
  };

  const save = async () => {
    try { await updateTheme(local); toast.success("Pengaturan berhasil disimpan"); }
    catch { toast.error("Gagal menyimpan"); }
  };
  const applyPreset = (p) => setLocal((l) => ({ ...l, primary: p.primary, primaryDark: p.primaryDark, accent: p.accent }));

  return (
    <div>
      <PageHeader title="Pengaturan Aplikasi" subtitle="Kustomisasi tampilan aplikasi (khusus Super Admin)" icon={Settings}
        action={<div className="flex gap-2"><Button variant="outline" onClick={async () => { await resetTheme(); setLocal(theme); toast.success("Direset ke default"); }}><RotateCcw className="h-4 w-4 mr-1" />Reset</Button><Button className="brand-btn" onClick={save}><Save className="h-4 w-4 mr-1" />Simpan</Button></div>} />
      <Tabs defaultValue="branding">
        <TabsList className="mb-4">
          <TabsTrigger value="branding"><ImageIcon className="h-4 w-4 mr-1" />Logo & Icon</TabsTrigger>
          <TabsTrigger value="header"><Type className="h-4 w-4 mr-1" />Header & Teks</TabsTrigger>
          <TabsTrigger value="theme"><Palette className="h-4 w-4 mr-1" />Tema Warna</TabsTrigger>
        </TabsList>
        <TabsContent value="branding">
          <div className="grid md:grid-cols-2 gap-5">
            <Card><CardContent className="p-6">
              <h3 className="font-bold mb-1">Logo Aplikasi</h3><p className="text-xs text-slate-500 mb-4">Ditampilkan di header, sidebar, dan halaman login. Format PNG/JPG, maks 2MB.</p>
              <div className="flex items-center gap-4 mb-4"><img src={logoPreview} alt="logo" className="h-24 w-24 rounded-full object-cover shadow-lg border-4 border-emerald-50" /><div><input type="file" accept="image/*" id="logo" className="hidden" onChange={(e) => handleFile(e, "logo")} /><Label htmlFor="logo" className="inline-block cursor-pointer px-4 py-2 rounded-lg brand-btn text-white text-sm font-semibold">Unggah Logo Baru</Label></div></div>
            </CardContent></Card>
            <Card><CardContent className="p-6">
              <h3 className="font-bold mb-1">Favicon (Icon Browser)</h3><p className="text-xs text-slate-500 mb-4">Ikon yang muncul di tab browser. Sebaiknya 64×64 atau 128×128 px.</p>
              <div className="flex items-center gap-4 mb-4"><img src={local.favicon} alt="favicon" className="h-16 w-16 rounded-lg object-cover shadow border" /><div><input type="file" accept="image/*" id="favicon" className="hidden" onChange={(e) => handleFile(e, "favicon")} /><Label htmlFor="favicon" className="inline-block cursor-pointer px-4 py-2 rounded-lg brand-outline-btn text-sm font-semibold">Unggah Favicon</Label></div></div>
            </CardContent></Card>
          </div>
        </TabsContent>
        <TabsContent value="header">
          <Card><CardContent className="p-6 space-y-4">
            <div><Label>Nama Aplikasi</Label><Input value={local.appName} onChange={(e) => setLocal({ ...local, appName: e.target.value })} /></div>
            <div><Label>Tagline / Motto</Label><Input value={local.appTagline} onChange={(e) => setLocal({ ...local, appTagline: e.target.value })} /></div>
            <div><Label>Judul Header (ditampilkan besar di atas)</Label><Input value={local.headerTitle} onChange={(e) => setLocal({ ...local, headerTitle: e.target.value })} /></div>
            <div><Label>Teks Sambutan</Label><Textarea rows={3} value={local.welcomeText} onChange={(e) => setLocal({ ...local, welcomeText: e.target.value })} /></div>
            <div className="rounded-xl border-2 border-dashed border-emerald-200 p-4 bg-emerald-50/30">
              <div className="text-xs text-emerald-700 font-semibold mb-2">PREVIEW HEADER</div>
              <div className="font-bold text-slate-800 text-lg" style={{ fontFamily: "Poppins, sans-serif" }}>{local.headerTitle}</div>
              <div className="text-xs text-amber-600 font-semibold tracking-widest">{local.appTagline}</div>
            </div>
          </CardContent></Card>
        </TabsContent>
        <TabsContent value="theme">
          <Card><CardContent className="p-6">
            <h3 className="font-bold mb-3">Preset Tema</h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-6">
              {PRESETS.map((p) => (
                <button key={p.name} onClick={() => applyPreset(p)} className={`p-3 rounded-xl border-2 text-left transition ${local.primary === p.primary ? "border-emerald-500 shadow-md" : "border-slate-200 hover:border-emerald-300"}`}>
                  <div className="flex gap-1 mb-2">
                    <div className="h-6 w-6 rounded" style={{ background: p.primary }} />
                    <div className="h-6 w-6 rounded" style={{ background: p.primaryDark }} />
                    <div className="h-6 w-6 rounded" style={{ background: p.accent }} />
                  </div>
                  <div className="text-sm font-semibold text-slate-800">{p.name}</div>
                </button>
              ))}
            </div>
            <h3 className="font-bold mb-3">Kustom Warna</h3>
            <div className="grid md:grid-cols-3 gap-4">
              {[{ k: "primary", label: "Primer" }, { k: "primaryDark", label: "Primer Gelap" }, { k: "accent", label: "Aksen" }].map((c) => (
                <div key={c.k}><Label>{c.label}</Label><div className="flex gap-2 mt-1"><input type="color" value={local[c.k]} onChange={(e) => setLocal({ ...local, [c.k]: e.target.value })} className="h-10 w-14 rounded cursor-pointer border" /><Input value={local[c.k]} onChange={(e) => setLocal({ ...local, [c.k]: e.target.value })} /></div></div>
              ))}
            </div>
            <div className="mt-6 rounded-xl p-6" style={{ background: `linear-gradient(135deg, ${local.primary}, ${local.primaryDark})` }}>
              <div className="text-white font-bold text-lg" style={{ fontFamily: "Poppins, sans-serif" }}>Preview Tema Warna</div>
              <div className="text-white/80 text-sm mt-1">Gradient primer akan digunakan pada tombol, sidebar aktif, dan header dashboard.</div>
              <button className="mt-3 px-4 py-2 rounded-lg font-semibold text-sm" style={{ background: local.accent, color: "#fff" }}>Tombol Aksen</button>
            </div>
          </CardContent></Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};
export default Pengaturan;
